.PHONY: help build up down restart logs status clean test

# Переменные
COMPOSE_FILE = docker-compose.yml
SERVICE_NAME = telegram-bot
DOCKER_PATH = /Applications/Docker.app/Contents/Resources/bin

# Цвета для вывода
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
NC = \033[0m # No Color

help: ## Показать справку по командам
	@echo "$(GREEN)GitHub Release Telegram Bot - Команды управления$(NC)"
	@echo ""
	@echo "$(YELLOW)Основные команды:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(YELLOW)Примеры:$(NC)"
	@echo "  make build    # Собрать Docker образ"
	@echo "  make up       # Запустить бота"
	@echo "  make logs     # Показать логи"
	@echo "  make status   # Показать статус"

build: ## Собрать Docker образ
	@echo "$(GREEN)Сборка Docker образа...$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) build --no-cache
	@echo "$(GREEN)Образ собран успешно!$(NC)"

up: ## Запустить бота
	@echo "$(GREEN)Запуск бота...$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) up -d
	@echo "$(GREEN)Бот запущен!$(NC)"
	@echo "$(YELLOW)Проверьте статус: make status$(NC)"

down: ## Остановить бота
	@echo "$(YELLOW)Остановка бота...$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)Бот остановлен!$(NC)"

restart: ## Перезапустить бота
	@echo "$(YELLOW)Перезапуск бота...$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) restart
	@echo "$(GREEN)Бот перезапущен!$(NC)"

logs: ## Показать логи бота
	@echo "$(GREEN)Логи бота (Ctrl+C для выхода):$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) logs -f $(SERVICE_NAME)

logs-tail: ## Показать последние логи
	@echo "$(GREEN)Последние логи бота:$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) logs --tail=50 $(SERVICE_NAME)

status: ## Показать статус контейнеров
	@echo "$(GREEN)Статус контейнеров:$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) ps
	@echo ""
	@echo "$(GREEN)Последние логи:$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) logs --tail=10 $(SERVICE_NAME)

clean: ## Очистить Docker ресурсы
	@echo "$(YELLOW)Очистка Docker ресурсов...$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) down --volumes --remove-orphans
	$(DOCKER_PATH)/docker system prune -f
	@echo "$(GREEN)Очистка завершена!$(NC)"

test: ## Запустить тесты (если есть)
	@echo "$(GREEN)Запуск тестов...$(NC)"
	@if [ -f requirements.txt ]; then \
		pip install -r requirements.txt; \
	fi
	@python -m py_compile bot.py
	@echo "$(GREEN)Тесты пройдены!$(NC)"

shell: ## Войти в контейнер бота
	@echo "$(GREEN)Вход в контейнер бота...$(NC)"
	$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) exec $(SERVICE_NAME) /bin/bash

health: ## Проверить здоровье бота
	@echo "$(GREEN)Проверка здоровья бота...$(NC)"
	@if $(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) ps | grep -q "Up"; then \
		echo "$(GREEN)✓ Бот работает$(NC)"; \
		@$(DOCKER_PATH)/docker compose -f $(COMPOSE_FILE) exec -T $(SERVICE_NAME) python -c "import requests; print('Pipeline server check:', requests.get('http://host.docker.internal:8080/health', timeout=5).status_code)" 2>/dev/null || echo "$(YELLOW)⚠ Pipeline server недоступен$(NC)"; \
	else \
		echo "$(RED)✗ Бот не работает$(NC)"; \
		exit 1; \
	fi

install: ## Установить зависимости для локальной разработки
	@echo "$(GREEN)Установка зависимостей...$(NC)"
	pip install -r requirements.txt
	@echo "$(GREEN)Зависимости установлены!$(NC)"

dev: ## Запустить бота в режиме разработки
	@echo "$(GREEN)Запуск в режиме разработки...$(NC)"
	@if [ ! -f .env ]; then \
		echo "$(YELLOW)Создание .env файла...$(NC)"; \
		cp .env.example .env 2>/dev/null || echo "$(RED)Файл .env.example не найден!$(NC)"; \
	fi
	python bot.py

.PHONY: help build up down restart logs status clean test shell health install dev
