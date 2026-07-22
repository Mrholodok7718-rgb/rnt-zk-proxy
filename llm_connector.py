import requests
import json

class OllamaConnector:
    def __init__(self, model_name="llama3"):
        # Стандартный локальный адрес сервера Ollama
        self.api_url = "http://localhost:11434/api/generate"
        self.model_name = model_name

    def ask(self, system_prompt: str, user_payload: str) -> str:
        """Отправляет замаскированный код и запрос в локальную нейросеть"""
        full_prompt = f"{system_prompt}\n\nКОД ДЛЯ АНАЛИЗА:\n{user_payload}"
        
        payload = {
            "model": self.model_name,
            "prompt": full_prompt,
            "stream": False  # Для MVP ждем полный ответ, без стриминга
        }
        
        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "[ОШИБКА: Пустой ответ от модели]")
        except requests.exceptions.RequestException as e:
            return f"[CRITICAL] Локальный сервер Ollama недоступен. Проверь, запущен ли он. Ошибка: {e}"

if __name__ == "__main__":
    # Локальный тест коннектора
    ai = OllamaConnector()
    print("Отправка тестового пинга в Ollama...")
    answer = ai.ask("Ты AI-ассистент.", "Скажи 'Узел RNT на связи' коротко.")
    print("\n[ОТВЕТ LLM]:\n", answer)