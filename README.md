# 🤖 GitHub Release Telegram Bot

Телеграм бот для автоматического триггера пайплайна релизов GitHub репозиториев.

## 🚀 Возможности

Бот автоматически:
1. **Собирает список новых коммитов** из указанного репозитория
2. **Применяет семантическое версионирование** на основе анализа коммитов
3. **Генерирует Release Notes** с помощью LLM YandexGpt-lite
4. **Создает GitHub Release** с автоматическими тегами и описанием

## 📋 Команды бота

- `/start` - Приветственное сообщение и инструкции
- `/release` - Запуск пайплайна релиза
- `/status` - Проверка статуса системы
- `/help` - Подробная справка

## 🏗️ Архитектура

```
┌─────────────────┐    HTTP POST    ┌──────────────────┐
│  Telegram Bot   │ ──────────────► │ Pipeline Server  │
│   (Docker)      │                 │   (Docker)       │
└─────────────────┘                 └──────────────────┘
         │                                   │
         │                                   ▼
         │                          ┌──────────────────┐
         │                          │   GitHub API     │
         │                          │                  │
         │                          │ • Create Release │
         │                          │ • Generate Tags  │
         │                          │ • Update Notes   │
         └──────────────────────────┴──────────────────┘
```

## 🐳 Развертывание с Docker

### Предварительные требования

- Docker и Docker Compose
- Запущенный пайплайн-сервер на порту 8080
- Токен Telegram бота от @BotFather

### Быстрый запуск

1. **Клонируйте репозиторий:**
```bash
git clone <your-repo>
cd release-tg-bot
```

2. **Настройте переменные окружения:**
```bash
cp .env.example .env
# Отредактируйте .env файл с вашими настройками
```

3. **Запустите бота:**
```bash
docker-compose up -d
```

4. **Проверьте статус:**
```bash
docker-compose logs -f telegram-bot
```

### Переменные окружения

| Переменная | Описание | Значение по умолчанию |
|------------|----------|----------------------|
| `BOT_TOKEN` | Токен Telegram бота | `8425270301:AAEmeTt9nYr_Z_wi6obaJBfnYDGzUbIU6Zs` |
| `PIPELINE_SERVER_URL` | URL пайплайн-сервера | `http://host.docker.internal:8080` |
| `DEFAULT_REPOSITORY` | GitHub репозиторий | `https://github.com/lomakinroman97/simpleAppDay15` |
| `DEFAULT_BRANCH` | Ветка для релиза | `main` |

## 🔧 Конфигурация

### Настройка репозитория

По умолчанию бот настроен на работу с репозиторием `lomakinroman97/simpleAppDay15`. Для изменения:

1. Отредактируйте переменную `DEFAULT_REPOSITORY` в `.env` файле
2. Укажите нужную ветку в `DEFAULT_BRANCH`
3. Перезапустите контейнер: `docker-compose restart`

### Настройка пайплайн-сервера

Бот ожидает, что пайплайн-сервер доступен по адресу `http://host.docker.internal:8080` и имеет endpoint:

```
POST /api/release/trigger/sync
Content-Type: application/json

{
  "repository": "https://github.com/user/repo",
  "branch": "main"
}
```

## 📊 API Endpoints

### Триггер релиза

**Endpoint:** `POST /api/release/trigger/sync`

**Request Body:**
```json
{
  "repository": "https://github.com/lomakinroman97/simpleAppDay15",
  "branch": "main"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Релиз номер 1.0.2 успешно создан и опубликован в репозитории",
  "version": "1.0.2",
  "pipelineId": "1756045447812",
  "releaseNotes": "## Что нового в версии 1.0.2\n\n### 📱 Описание\nЭто первая версия приложения.\n\n### 🔧 Технические детали\n—"
}
```

## 🚨 Устранение неполадок

### Бот не отвечает

1. Проверьте логи: `docker-compose logs telegram-bot`
2. Убедитесь, что токен бота корректный
3. Проверьте, что бот запущен: `docker-compose ps`

### Ошибка соединения с сервером

1. Убедитесь, что пайплайн-сервер запущен
2. Проверьте URL в переменной `PIPELINE_SERVER_URL`
3. Убедитесь, что сервер доступен из Docker-контейнера

### Проблемы с Docker

1. Проверьте статус контейнеров: `docker-compose ps`
2. Пересоберите образ: `docker-compose build --no-cache`
3. Перезапустите сервисы: `docker-compose down && docker-compose up -d`

## 📝 Логирование

Логи бота сохраняются в директории `./logs` и доступны через:

```bash
# Просмотр логов в реальном времени
docker-compose logs -f telegram-bot

# Просмотр последних 100 строк
docker-compose logs --tail=100 telegram-bot
```

## 🔒 Безопасность

- Бот запускается от непривилегированного пользователя
- Токены хранятся в переменных окружения
- Сетевая изоляция через Docker networks
- Health checks для мониторинга состояния

## 🤝 Разработка

### Локальная разработка

1. Установите зависимости: `pip install -r requirements.txt`
2. Создайте `.env` файл с вашими настройками
3. Запустите бота: `python bot.py`

### Тестирование

```bash
# Запуск тестов (если есть)
python -m pytest

# Проверка синтаксиса
python -m py_compile bot.py
```

## 📞 Поддержка

При возникновении проблем:

1. Проверьте логи бота
2. Убедитесь в корректности конфигурации
3. Проверьте доступность пайплайн-сервера
4. Создайте issue в репозитории проекта

## 📄 Лицензия

MIT License - см. файл LICENSE для деталей.
