# Habit Tracker (DRF)

Backend-сервис трекера полезных привычек (курсовой проект по DRF).
Проект использует Django + DRF, PostgreSQL, Redis, Celery/Celery Beat и Telegram-уведомления.

## Стек
- Python 3.12, Django 5, Django REST Framework
- PostgreSQL
- Redis
- Celery + django-celery-beat (периодические напоминания)
- Nginx (reverse proxy)
- Docker / Docker Compose
- GitHub Actions (CI/CD)

## Структура сервисов (docker-compose)
- `web` — Django-приложение (gunicorn)
- `db` — PostgreSQL
- `redis` — брокер/бэкенд результатов для Celery
- `celery` — Celery worker
- `celery-beat` — планировщик периодических задач
- `nginx` — reverse proxy, раздача статики и медиа

---

## 1. Запуск проекта локально (Docker Compose)

### Требования
- Docker Desktop / Docker Engine + Docker Compose v2
- Git

### Шаги
1. Клонируйте репозиторий и перейдите в папку проекта:
   ```bash
   git clone https://github.com/Irina-Koh/habit_tracker.git
   cd habit_tracker
   ```

2. Создайте файл окружения из шаблона и заполните значения:
   ```bash
   cp .env.example .env
   ```
   Минимально проверьте/задайте: `SECRET_KEY`, `POSTGRES_*`, `TELEGRAM_TOKEN` (если нужны уведомления), `ALLOWED_HOSTS`.

3. Запустите все сервисы одной командой:
   ```bash
   docker compose up -d --build
   ```

4. Проверка статуса:
   ```bash
   docker compose ps
   docker compose logs -f web
   ```

5. Приложение будет доступно по адресу:
   - API / Admin: `http://localhost/admin/`
   - Swagger: `http://localhost/swagger/`
   - Redoc: `http://localhost/redoc/`

### Полезные команды
```bash
# остановить
docker compose down

# остановить и удалить volumes (сброс БД)
docker compose down -v

# выполнить миграции вручную (обычно выполняются автоматически при старте web)
docker compose exec web python manage.py migrate

# создать суперпользователя
docker compose exec web python manage.py createsuperuser

# посмотреть логи отдельных сервисов
docker compose logs -f celery
docker compose logs -f celery-beat
docker compose logs -f nginx
```

> Примечание: при старте контейнера `web` автоматически выполняются `migrate` и `collectstatic` (см. `entrypoint.sh`).

---

## 2. Локальный запуск без Docker (для разработки)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # и настройте POSTGRES_HOST=localhost, CELERY_* на localhost redis
python manage.py migrate
python manage.py runserver
```
Для периодических задач отдельно запустите Redis, Celery worker и Celery beat.

---

## 3. CI/CD (GitHub Actions)

Workflow: `.github/workflows/ci-cd.yml`

### Что делает pipeline
1. **lint-and-test** (на `push` и `pull_request`)
   - поднимает сервисы PostgreSQL и Redis в GitHub Actions;
   - устанавливает зависимости;
   - запускает линтинг: `flake8 .`;
   - запускает проверки и тесты: `python manage.py check`, `python manage.py migrate --noinput`, `python manage.py test`.

2. **build** (после успешных тестов)
   - проверяет `docker compose config`;
   - собирает Docker-образы (`docker compose build`) — проверка собираемости.

3. **deploy** (только при `push` в `main`/`develop`/`development` и после успешной сборки)
   - подключается к серверу по SSH;
   - клонирует/обновляет код в `DEPLOY_PATH`;
   - выполняет `docker compose up -d --build` на сервере.

### Настройка GitHub Secrets (для деплоя)
Добавьте в репозитории: `Settings -> Secrets and variables -> Actions -> New repository secret`

- `SSH_HOST` — IP/домен сервера (Yandex Cloud VM)
- `SSH_USER` — пользователь для SSH (например, `ubuntu`)
- `SSH_PRIVATE_KEY` — приватный SSH-ключ (PEM) для доступа к серверу
- `SSH_PORT` — порт SSH (обычно `22`, можно не задавать)
- `DEPLOY_PATH` — путь к проекту на сервере (например, `/opt/habit_tracker`)

> Важно: на сервере должен быть создан файл `.env` с реальными секретами. При первом деплое workflow создаст `.env` из `.env.example` и остановится с подсказкой — заполните `.env` и перезапустите деплой.

---

## 4. Подготовка удаленного сервера (Yandex Cloud VM) и деплой

Ниже пример для Ubuntu 22.04/24.04.

### 4.1. Подготовка сервера
Подключитесь по SSH и установите Docker + Compose plugin:
```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo tee /etc/apt/keyrings/docker.asc > /dev/null
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo \"$VERSION_CODENAME\") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# (опционально) запуск docker без sudo для пользователя деплоя
sudo usermod -aG docker $USER
# после этого перелогиньтесь по SSH
```

Проверьте:
```bash
docker --version
docker compose version
```

Откройте порт `80` в firewall/security group Yandex Cloud (и `22` для SSH).

### 4.2. Настройка SSH-доступа для GitHub Actions
1. На своей машине (или на сервере) создайте отдельную ключевую пару для деплоя:
   ```bash
   ssh-keygen -t ed25519 -C "github-actions-deploy" -f habit_tracker_deploy
   ```
2. Публичный ключ (`habit_tracker_deploy.pub`) добавьте на сервер в `~/.ssh/authorized_keys` пользователя деплоя.
3. Приватный ключ (`habit_tracker_deploy`) добавьте в GitHub Secret `SSH_PRIVATE_KEY`.
4. Убедитесь, что пользователь имеет доступ к `DEPLOY_PATH` и к Docker.

### 4.3. Первый деплой
1. Создайте каталог на сервере (пример):
   ```bash
   sudo mkdir -p /opt/habit_tracker
   sudo chown -R $USER:$USER /opt/habit_tracker
   ```
2. Создайте `/opt/habit_tracker/.env` на основе `.env.example` и заполните реальные значения:
   - `SECRET_KEY` (случайная строка)
   - `DEBUG=False`
   - `ALLOWED_HOSTS=<IP_сервера>,<домен>`
   - `CSRF_TRUSTED_ORIGINS=http://<IP_сервера>` (или https-домен)
   - `POSTGRES_DB/USER/PASSWORD` (надежный пароль)
   - `TELEGRAM_TOKEN` (если используется)

3. Сделайте `push` в ветку `main`/`develop`/`development` (или запустите workflow повторно) — GitHub Actions выполнит деплой.

### 4.4. Проверка после деплоя
На сервере:
```bash
cd /opt/habit_tracker
docker compose ps
docker compose logs -f web
docker compose logs -f celery
docker compose logs -f celery-beat
```

Проверка в браузере:
- `http://<IP_сервера>/admin/`
- `http://<IP_сервера>/swagger/`

---

## 5. Примечания по проекту

- В `docker-compose.yml` для контейнеров приложения заданы `POSTGRES_HOST=db` и `CELERY_* = redis://redis:6379/0`, поэтому внутри Docker-сети сервисы подключаются по именам контейнеров.
- Nginx проксирует запросы к `web:8000` и раздает `/static/` и `/media/`.
- Миграции и сбор статики выполняются автоматически при старте `web` контейнера.
- Для Celery Beat используется планировщик `django_celery_beat.schedulers:DatabaseScheduler`.

## 6. Переменные окружения
См. шаблон: `.env.example`.