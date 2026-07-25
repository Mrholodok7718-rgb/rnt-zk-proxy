import customtkinter as ctk
import threading
from core_masker import ZKMasker
from llm_connector import OllamaConnector

# --- Визуальная архитектура RNT ---
BG_COLOR = "#000000"
PANEL_COLOR = "#070709"
ACCENT_COLOR = "#00D4FF"
TEXT_COLOR = "#FFFFFF"
MUTED_TEXT = "#5A5A66"

ctk.set_appearance_mode("dark")

class RNTZKProxyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("RNT ZK-Proxy Engine")
        self.geometry("1100x750")
        self.configure(fg_color=BG_COLOR)

        # Инициализация ядра
        self.masker = ZKMasker()
        self.llm = OllamaConnector(model_name="llama3")
        
        self.system_instruction = """Ты Senior AI-инженер. 
СТРОГИЕ ПРАВИЛА:
1. Отвечай ИСКЛЮЧИТЕЛЬНО на русском языке.
2. Проанализируй код, найди ошибки и выдай исправленный вариант.
3. НИКОГДА не изменяй названия переменных, которые начинаются с __RNT_. Оставляй их точно в таком же виде.
4. Не давай советов по выносу переменных в окружение (os.environ)."""

        self._build_ui()

    def _build_ui(self):
        # Настройка сетки
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Заголовок
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 10))
        
        self.logo_label = ctk.CTkLabel(
            self.header_frame, text="RNT ZK-PROXY", 
            font=ctk.CTkFont(family="Consolas", size=28, weight="bold"), 
            text_color=ACCENT_COLOR
        )
        self.logo_label.pack(side="left")

        self.status_label = ctk.CTkLabel(
            self.header_frame, text="● Система готова к работе", 
            font=ctk.CTkFont(size=14), text_color=MUTED_TEXT
        )
        self.status_label.pack(side="right")

        # Левая панель: Ввод кода
        self.input_frame = ctk.CTkFrame(self, fg_color=PANEL_COLOR, corner_radius=10, border_width=1, border_color="#15151A")
        self.input_frame.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=10)
        self.input_frame.grid_rowconfigure(1, weight=1)
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.input_label = ctk.CTkLabel(
            self.input_frame, text="ИСХОДНЫЙ КОД (LOCAL)", 
            font=ctk.CTkFont(weight="bold", size=12), text_color=MUTED_TEXT
        )
        self.input_label.grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))

        self.input_textbox = ctk.CTkTextbox(
            self.input_frame, fg_color="transparent", text_color=TEXT_COLOR,
            font=ctk.CTkFont(family="Consolas", size=14), wrap="word"
        )
        self.input_textbox.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Правая панель: Вывод AI
        self.output_frame = ctk.CTkFrame(self, fg_color=PANEL_COLOR, corner_radius=10, border_width=1, border_color="#15151A")
        self.output_frame.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=10)
        self.output_frame.grid_rowconfigure(1, weight=1)
        self.output_frame.grid_columnconfigure(0, weight=1)

        self.output_label = ctk.CTkLabel(
            self.output_frame, text="БЕЗОПАСНЫЙ ОТВЕТ (AI)", 
            font=ctk.CTkFont(weight="bold", size=12), text_color=ACCENT_COLOR
        )
        self.output_label.grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))

        self.output_textbox = ctk.CTkTextbox(
            self.output_frame, fg_color="transparent", text_color=TEXT_COLOR,
            font=ctk.CTkFont(family="Consolas", size=14), wrap="word", state="disabled"
        )
        self.output_textbox.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Нижняя панель: Кнопка отправки
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=20, pady=(10, 20))
        self.action_frame.grid_columnconfigure(0, weight=1)

        self.send_btn = ctk.CTkButton(
            self.action_frame, text="ЗАМАСКИРОВАТЬ И ОТПРАВИТЬ",
            fg_color="transparent", border_width=1.5, border_color=ACCENT_COLOR,
            text_color=ACCENT_COLOR, hover_color="#05151D", corner_radius=6, height=45,
            font=ctk.CTkFont(weight="bold", size=15),
            command=self.process_request
        )
        self.send_btn.grid(row=0, column=0, sticky="ew")

    def process_request(self):
        user_code = self.input_textbox.get("1.0", "end-1c").strip()
        if not user_code:
            self.status_label.configure(text="[!] Введите код для анализа", text_color="#FF4444")
            return

        # Блокируем интерфейс от двойных кликов
        self.send_btn.configure(state="disabled", text="ОБРАБОТКА ИИ...")
        self.status_label.configure(text="● Маскировка и генерация ответа...", text_color=ACCENT_COLOR)
        
        # Очищаем поле вывода
        self.output_textbox.configure(state="normal")
        self.output_textbox.delete("1.0", "end")
        self.output_textbox.configure(state="disabled")

        # Запускаем тяжелый процесс в фоне, чтобы интерфейс не завис
        threading.Thread(target=self._async_worker, args=(user_code,), daemon=True).start()

    def _async_worker(self, user_code):
        try:
            # 1. ZK Маскировка
            safe_payload = self.masker.mask(user_code)
            
            # 2. Отправка в Ollama
            ai_response = self.llm.ask(self.system_instruction, safe_payload)
            
            # 3. ZK Восстановление
            final_output = self.masker.unmask(ai_response)

            # Обновление UI через основной поток
            self.after(0, lambda: self._update_output(final_output))
        except Exception as e:
            self.after(0, lambda: self._handle_error(str(e)))

    def _update_output(self, result):
        self.output_textbox.configure(state="normal")
        self.output_textbox.insert("1.0", result)
        self.output_textbox.configure(state="disabled")
        
        self.send_btn.configure(state="normal", text="ЗАМАСКИРОВАТЬ И ОТПРАВИТЬ")
        self.status_label.configure(text="● Готово", text_color=MUTED_TEXT)

    def _handle_error(self, error_msg):
        self.output_textbox.configure(state="normal")
        self.output_textbox.insert("1.0", f"КРИТИЧЕСКАЯ ОШИБКА:\n{error_msg}")
        self.output_textbox.configure(state="disabled")
        
        self.send_btn.configure(state="normal", text="ЗАМАСКИРОВАТЬ И ОТПРАВИТЬ")
        self.status_label.configure(text="[!] Ошибка выполнения", text_color="#FF4444")

if __name__ == "__main__":
    app = RNTZKProxyApp()
    app.mainloop()