#!/bin/bash

# Скрипт для запуска GitHub Release Telegram Bot без Docker

set -e

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Запуск GitHub Release Telegram Bot...${NC}"

# Проверяем наличие Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 не найден. Установите Python3 и попробуйте снова.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python3 найден: $(python3 --version)${NC}"

# Проверяем наличие .env файла
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  Файл .env не найден. Создаю из env.example...${NC}"
    if [ -f env.example ]; then
        cp env.example .env
        echo -e "${GREEN}✅ Файл .env создан${NC}"
        echo -e "${YELLOW}⚠️  Отредактируйте .env файл с вашими настройками перед запуском${NC}"
    else
        echo -e "${RED}❌ Файл env.example не найден${NC}"
        exit 1
    fi
fi

# Проверяем зависимости
echo -e "${BLUE}📦 Проверка зависимостей...${NC}"
if ! python3 -c "import telegram, requests, dotenv" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  Зависимости не установлены. Устанавливаю...${NC}"
    pip3 install -r requirements.txt
    echo -e "${GREEN}✅ Зависимости установлены${NC}"
else
    echo -e "${GREEN}✅ Все зависимости уже установлены${NC}"
fi

# Проверяем синтаксис
echo -e "${BLUE}🔍 Проверка синтаксиса...${NC}"
if python3 -m py_compile bot.py; then
    echo -e "${GREEN}✅ Синтаксис корректен${NC}"
else
    echo -e "${RED}❌ Ошибка синтаксиса в bot.py${NC}"
    exit 1
fi

# Показываем конфигурацию
echo -e "${BLUE}⚙️  Конфигурация:${NC}"
echo -e "  • Бот: @github_repo_release_bot"
echo -e "  • Сервер: http://host.docker.internal:8080"
echo -e "  • Репозиторий: https://github.com/lomakinroman97/simpleAppDay15"
echo -e "  • Ветка: main"

echo -e "${BLUE}📋 Доступные команды:${NC}"
echo -e "  • /start - Приветственное сообщение"
echo -e "  • /release - Запуск пайплайна релиза"
echo -e "  • /status - Статус системы"
echo -e "  • /help - Справка"

echo -e "${YELLOW}⚠️  Убедитесь, что пайплайн-сервер запущен на порту 8080${NC}"
echo -e "${GREEN}🚀 Запускаю бота...${NC}"

# Запускаем бота
python3 bot.py
