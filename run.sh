#!/bin/bash

# GitHub Release Telegram Bot - Скрипт управления

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Функция для вывода сообщений
print_message() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Проверка наличия Docker
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker не установлен. Установите Docker и попробуйте снова."
        exit 1
    fi
    
    print_success "Docker найден"
}

# Проверка наличия .env файла
check_env() {
    if [ ! -f .env ]; then
        print_warning "Файл .env не найден. Создаю из .env.example..."
        if [ -f .env.example ]; then
            cp .env.example .env
            print_success "Файл .env создан из .env.example"
            print_warning "Отредактируйте .env файл с вашими настройками перед запуском"
        else
            print_error "Файл .env.example не найден. Создайте .env файл вручную."
            exit 1
        fi
    fi
}

# Функция запуска
start_bot() {
    print_message "Запуск GitHub Release Telegram Bot..."
    docker compose up -d
    print_success "Бот запущен!"
    
    # Показываем статус
    sleep 2
    show_status
}

# Функция остановки
stop_bot() {
    print_message "Остановка бота..."
    docker compose down
    print_success "Бот остановлен!"
}

# Функция перезапуска
restart_bot() {
    print_message "Перезапуск бота..."
    docker compose restart
    print_success "Бот перезапущен!"
    
    # Показываем статус
    sleep 2
    show_status
}

# Функция показа статуса
show_status() {
    print_message "Статус контейнеров:"
    docker compose ps
    
    echo ""
    print_message "Последние логи бота:"
    docker compose logs --tail=20 telegram-bot
}

# Функция показа логов
show_logs() {
    print_message "Показ логов бота (Ctrl+C для выхода):"
    docker compose logs -f telegram-bot
}

# Функция сборки образа
build_image() {
    print_message "Сборка Docker образа..."
    docker compose build --no-cache
    print_success "Образ собран!"
}

# Функция очистки
cleanup() {
    print_message "Очистка Docker ресурсов..."
    docker compose down --volumes --remove-orphans
    docker system prune -f
    print_success "Очистка завершена!"
}

# Функция проверки здоровья
health_check() {
    print_message "Проверка здоровья бота..."
    
    if docker compose ps | grep -q "Up"; then
        print_success "Бот работает!"
        
        # Проверяем health check
        if docker compose exec -T telegram-bot python -c "
import requests
try:
    response = requests.get('http://host.docker.internal:8080/health', timeout=5)
    print(f'Pipeline server status: {response.status_code}')
except Exception as e:
    print(f'Pipeline server error: {e}')
" 2>/dev/null; then
            print_success "Health check пройден!"
        else
            print_warning "Health check не пройден. Проверьте доступность пайплайн-сервера."
        fi
    else
        print_error "Бот не работает!"
        exit 1
    fi
}

# Функция помощи
show_help() {
    echo "GitHub Release Telegram Bot - Скрипт управления"
    echo ""
    echo "Использование: $0 [КОМАНДА]"
    echo ""
    echo "Команды:"
    echo "  start       - Запустить бота"
    echo "  stop        - Остановить бота"
    echo "  restart     - Перезапустить бота"
    echo "  status      - Показать статус"
    echo "  logs        - Показать логи в реальном времени"
    echo "  build       - Пересобрать Docker образ"
    echo "  cleanup     - Очистить Docker ресурсы"
    echo "  health      - Проверить здоровье бота"
    echo "  help        - Показать эту справку"
    echo ""
    echo "Примеры:"
    echo "  $0 start    - Запустить бота"
    echo "  $0 logs     - Показать логи"
    echo "  $0 status   - Показать статус"
}

# Основная логика
main() {
    case "${1:-help}" in
        start)
            check_docker
            check_env
            start_bot
            ;;
        stop)
            check_docker
            stop_bot
            ;;
        restart)
            check_docker
            restart_bot
            ;;
        status)
            check_docker
            show_status
            ;;
        logs)
            check_docker
            show_logs
            ;;
        build)
            check_docker
            build_image
            ;;
        cleanup)
            check_docker
            cleanup
            ;;
        health)
            check_docker
            health_check
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Неизвестная команда: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# Запуск основной функции
main "$@"
