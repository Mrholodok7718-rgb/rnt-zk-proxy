import os
import time
import argparse
import sys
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
    print(f"{NEON_BLUE}            RNT ZK-PROXY ENGINE v1.0               {RESET}")
    print(f"{NEON_BLUE}==================================================={RESET}\n")

def process_payload(payload: str, masker: ZKMasker, llm: OllamaConnector, system_instruction: str):
    print(f"\n{DARK_GREY}[PROCESS] ZK-Маскировка уязвимых данных...{RESET}")
    safe_payload = masker.mask(payload)
    
    print(f"{DARK_GREY}[PROCESS] Отправка безопасного слепка в локальную LLM...{RESET}")
    ai_response = llm.ask(system_instruction, safe_payload)
    
    print(f"{DARK_GREY}[PROCESS] ZK-Реверс: восстановление исходных данных...{RESET}")
    final_output = masker.unmask(ai_response)
    
    print(f"\n{GREEN}[ВЫХОДНОЙ ПОТОК | БЕЗОПАСНЫЙ ОТВЕТ]:{RESET}")
    print(final_output)
    print(f"\n{DARK_GREY}---------------------------------------------------{RESET}\n")

def main():
    parser = argparse.ArgumentParser(description="RNT ZK-Proxy Engine - Zero-Knowledge LLM Middleware")
    parser.add_argument("-f", "--file", type=str, help="Путь к файлу с кодом для анализа", default=None)
    parser.add_argument("-m", "--model", type=str, help="Имя локальной модели Ollama", default="llama3")
    args = parser.parse_args()

    masker = ZKMasker()
    llm = OllamaConnector(model_name=args.model) 
    
    system_instruction = """Ты Senior AI-инженер. 
СТРОГИЕ ПРАВИЛА:
1. Отвечай ИСКЛЮЧИТЕЛЬНО на русском языке.
2. Проанализируй код, найди ошибки и выдай исправленный вариант.
3. НИКОГДА не изменяй названия переменных, которые начинаются с __RNT_. Оставляй их точно в таком же виде.
4. Не давай советов по выносу переменных в окружение (os.environ)."""
    
    print_header()
    print(f"{DARK_GREY}[SYSTEM] Инициализация модуля Zero-Knowledge...{RESET}")
    print(f"{DARK_GREY}[SYSTEM] Подключение к локальной ноде Ollama (Model: {args.model})...{RESET}")
    time.sleep(0.5)
    print(f"{NEON_BLUE}[SYSTEM] Движок готов. Абсолютная приватность активирована.{RESET}\n")
    
    # Режим обработки файла
    if args.file:
        if not os.path.exists(args.file):
            print(f"{NEON_BLUE}[ERROR] Файл {args.file} не найден.{RESET}")
            sys.exit(1)
        
        print(f"{DARK_GREY}[SYSTEM] Чтение файла: {args.file}{RESET}")
        with open(args.file, 'r', encoding='utf-8') as f:
            user_input = f.read()
        
        if user_input.strip():
            process_payload(user_input, masker, llm, system_instruction)
        return

    # Интерактивный режим
    try:
        while True:
            print(f"{NEON_BLUE}RNT_NODE >{RESET} Вставь фрагмент кода для анализа.")
            print(f"{DARK_GREY}(Напиши 'SEND' с новой строки для отправки или 'EXIT' для выхода){RESET}")
            
            lines = []
            while True:
                try:
                    line = input()
                except EOFError:
                    break
                
                if line.strip().upper() == 'EXIT':
                    print(f"\n{NEON_BLUE}[SYSTEM] Завершение работы прокси-сервера...{RESET}")
                    return
                if line.strip().upper() == 'SEND':
                    break
                lines.append(line)
                
            user_input = "\n".join(lines)
                
            if not user_input.strip():
                continue
                
            process_payload(user_input, masker, llm, system_instruction)
            
    except KeyboardInterrupt:
        print(f"\n\n{NEON_BLUE}[SYSTEM] Принудительное прерывание (Ctrl+C). Движок остановлен.{RESET}")

if __name__ == "__main__":
    main()