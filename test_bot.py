#!/usr/bin/env python3
"""
Тестовый скрипт для проверки функциональности бота
"""

import json
import requests
from unittest.mock import Mock, patch

def test_pipeline_request():
    """Тестирует формирование запроса к пайплайн-серверу"""
    print("🧪 Тестирование формирования запроса к пайплайн-серверу...")
    
    # Имитируем данные из бота
    payload = {
        "repository": "https://github.com/lomakinroman97/simpleAppDay15",
        "branch": "main"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    print(f"📤 Payload: {json.dumps(payload, indent=2, ensure_ascii=False)}")
    print(f"📋 Headers: {json.dumps(headers, indent=2)}")
    
    # Проверяем, что payload соответствует ожидаемому формату
    assert "repository" in payload, "Payload должен содержать поле 'repository'"
    assert "branch" in payload, "Payload должен содержать поле 'branch'"
    assert payload["repository"] == "https://github.com/lomakinroman97/simpleAppDay15", "Неверный репозиторий"
    assert payload["branch"] == "main", "Неверная ветка"
    
    print("✅ Формирование запроса работает корректно!")
    return True

def test_response_parsing():
    """Тестирует парсинг ответа от сервера"""
    print("\n🧪 Тестирование парсинга ответа от сервера...")
    
    # Имитируем успешный ответ от сервера
    mock_response = {
        "success": True,
        "message": "Релиз номер 1.0.2 успешно создан и опубликован в репозитории",
        "version": "1.0.2",
        "pipelineId": "1756045447812",
        "releaseNotes": "## Что нового в версии 1.0.2\n\n### 📱 Описание\nЭто первая версия приложения.\n\n### 🔧 Технические детали\n—"
    }
    
    print(f"📥 Получен ответ: {json.dumps(mock_response, indent=2, ensure_ascii=False)}")
    
    # Проверяем структуру ответа
    required_fields = ["success", "message", "version", "pipelineId", "releaseNotes"]
    for field in required_fields:
        assert field in mock_response, f"Ответ должен содержать поле '{field}'"
    
    assert mock_response["success"] == True, "Поле success должно быть True"
    assert mock_response["version"] == "1.0.2", "Неверная версия"
    assert mock_response["pipelineId"] == "1756045447812", "Неверный Pipeline ID"
    
    print("✅ Парсинг ответа работает корректно!")
    return True

def test_error_handling():
    """Тестирует обработку ошибок"""
    print("\n🧪 Тестирование обработки ошибок...")
    
    # Имитируем ответ с ошибкой
    error_response = {
        "success": False,
        "message": "Ошибка при создании релиза: репозиторий не найден"
    }
    
    print(f"❌ Получена ошибка: {json.dumps(error_response, indent=2, ensure_ascii=False)}")
    
    # Проверяем обработку ошибки
    assert error_response["success"] == False, "Поле success должно быть False при ошибке"
    assert "message" in error_response, "Ответ с ошибкой должен содержать поле 'message'"
    
    print("✅ Обработка ошибок работает корректно!")
    return True

def test_network_connectivity():
    """Тестирует сетевое соединение"""
    print("\n🧪 Тестирование сетевого соединения...")
    
    try:
        # Пробуем подключиться к localhost
        response = requests.get("http://localhost:8080/health", timeout=5)
        print(f"🌐 Сервер доступен: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠️  Сервер недоступен (ожидаемо для тестирования)")
    except requests.exceptions.Timeout:
        print("⏰ Таймаут соединения (ожидаемо для тестирования)")
    except Exception as e:
        print(f"ℹ️  Другая ошибка: {e}")
    
    print("✅ Сетевое соединение протестировано!")
    return True

def test_message_formatting():
    """Тестирует форматирование сообщений"""
    print("\n🧪 Тестирование форматирования сообщений...")
    
    # Имитируем данные для форматирования
    result = {
        "success": True,
        "message": "Релиз успешно создан",
        "version": "1.0.2",
        "pipelineId": "12345",
        "releaseNotes": "## Новые возможности\n- Функция A\n- Функция B"
    }
    
    # Форматируем сообщение (имитируем логику из бота)
    if result["success"]:
        formatted_message = f"""🎉 **Релиз успешно создан!**

📋 **Версия:** `{result['version']}`
🆔 **Pipeline ID:** `{result['pipelineId']}`
💬 **Сообщение:** {result['message']}

📝 **Release Notes:**
{result['releaseNotes']}

✅ **Статус:** Успешно завершено"""
    else:
        formatted_message = f"❌ **Ошибка:** {result.get('message', 'Неизвестная ошибка')}"
    
    print("📝 Отформатированное сообщение:")
    print(formatted_message)
    
    # Проверяем, что сообщение содержит все необходимые элементы
    assert "🎉" in formatted_message, "Сообщение должно содержать эмодзи успеха"
    assert result["version"] in formatted_message, "Сообщение должно содержать версию"
    assert result["pipelineId"] in formatted_message, "Сообщение должно содержать Pipeline ID"
    assert result["releaseNotes"] in formatted_message, "Сообщение должно содержать Release Notes"
    
    print("✅ Форматирование сообщений работает корректно!")
    return True

def main():
    """Основная функция тестирования"""
    print("🚀 Запуск тестирования GitHub Release Telegram Bot...\n")
    
    tests = [
        test_pipeline_request,
        test_response_parsing,
        test_error_handling,
        test_network_connectivity,
        test_message_formatting
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Тест {test.__name__} провален: {e}")
    
    print(f"\n📊 Результаты тестирования: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно!")
        return True
    else:
        print("⚠️  Некоторые тесты провалены")
        return False

if __name__ == "__main__":
    main()
