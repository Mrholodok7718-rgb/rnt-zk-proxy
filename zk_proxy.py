import os
import time
from core_masker import ZKMasker
from llm_connector import OllamaConnector

# ANSI-цвета
NEON_BLUE = '\033[94m'
DARK_GREY = '\033[90m'
GREEN = '\033[92m'
RESET = '\033[0m'

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    clear_screen()
    print(f"{NEON_BLUE}==================================================={RESET}")
    print(f"{NEON_BLUE}            RNT ZK-PROXY ENGINE v0.1               {RESET}")
    print(f"{NEON_BLUE}==================================================={RESET}\n")

def main():
    masker = ZKMasker()
    llm = OllamaConnector(model_name="llama3") 
    
    # Обновленный, жесткий системный промпт
    system_instruction = """Ты Senior AI-инженер. 
СТРОГИЕ ПРАВИЛА:
1. Отвечай ИСКЛЮЧИТЕЛЬНО на русском языке.
2. Проанализируй код, найди ошибки и выдай исправленный вариант.
3. НИКОГДА не изменяй названия переменных, которые начинаются с __RNT_. Оставляй их точно в таком же виде.
4. Не давай советов по выносу переменных в окружение (os.environ)."""
    
    print_header()
    print(f"{DARK_GREY}[SYSTEM] Инициализация модуля Zero-Knowledge...{RESET}")
    print(f"{DARK_GREY}[SYSTEM] Подключение к локальной ноде Ollama...{RESET}")
    time.sleep(0.5)
    print(f"{NEON_BLUE}[SYSTEM] Движок готов. Абсолютная приватность активирована.{RESET}\n")
    
    while True:
        print(f"{NEON_BLUE}RNT_NODE >{RESET} Вставь фрагмент кода для анализа (или 'exit'):")
        user_input = input(f"{DARK_GREY}>> {RESET}")
        
        if user_input.lower() == 'exit':
            print(f"\n{NEON_BLUE}[SYSTEM] Завершение работы прокси-сервера...{RESET}")
            break
            
        if not user_input.strip():
            continue
            
        print(f"\n{DARK_GREY}[PROCESS] ZK-Маскировка уязвимых данных...{RESET}")
        safe_payload = masker.mask(user_input)
        
        print(f"{DARK_GREY}[PROCESS] Отправка безопасного слепка в локальную LLM...{RESET}")
        ai_response = llm.ask(system_instruction, safe_payload)
        
        print(f"{DARK_GREY}[PROCESS] ZK-Реверс: восстановление исходных данных...{RESET}")
        final_output = masker.unmask(ai_response)
        
        print(f"\n{GREEN}[ВЫХОДНОЙ ПОТОК | БЕЗОПАСНЫЙ ОТВЕТ]:{RESET}")
        print(final_output)
        print(f"\n{DARK_GREY}---------------------------------------------------{RESET}\n")

if __name__ == "__main__":
    main()