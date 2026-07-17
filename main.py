import tkinter as tk
from tkinter import messagebox
import traceback

try:
    from orig_to_skinned import process_car_textures
    from green_mask import generate_green_mask
    import_error = None
except Exception as e:
    import_error = traceback.format_exc()
    process_car_textures = None
    generate_green_mask = None

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Skinned Tools")
        self.geometry("500x650")
        self.resizable(False, False)
        self.report_callback_exception = self.show_error
        self.create_widgets()

    def show_error(self, exc, val, tb):
        """Глобальный обработчик ошибок для кнопок."""
        err_trace = "".join(traceback.format_exception(exc, val, tb))
        print(err_trace)
        messagebox.showerror("Ошибка выполнения", 
                            f"В работе скрипта произошел сбой:\n\n{val}")

    def launch_converter(self):
        if process_car_textures:
            process_car_textures()
        else:
            messagebox.showerror("Ошибка импорта", f"Не удалось загрузить orig_to_skinned:\n{import_error}")

    def launch_masker(self):
        if generate_green_mask:
            generate_green_mask()
        else:
            messagebox.showerror("Ошибка импорта", f"Не удалось загрузить green_mask:\n{import_error}")

    def create_widgets(self):
        tk.Label(self, text="ᓚᘏᗢ", font=("Arial", 14, "bold")).pack(pady=(20, 10))
        tk.Label(self, text="Конвертер в Skinned", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        conv_text = (
            "Позволяет преобразовывать набор текстур для шейдера bumpdiffuse_envalphagloss_spec в Skinned.\n\n"
            "Инструкция: выберите оригинальные DIFFUSE, BUMP и MASK (из М113 или созданную через Green Mask), "
            "установите множители — и получите готовый набор для CommunityRemaster.\n\n"
            "В TME: albedo -> DETAIL, lightmap -> LIGHTMAP. Текстуру DIFFUSE замените на паттерн из shared. Не трогайте BUMP и CUBEMAP, установите шейдер Skinned.fx"
        )
        tk.Label(self, text=conv_text, font=("Arial", 10), justify=tk.LEFT, wraplength=420).pack(pady=5, padx=20)
        tk.Button(self, text="Конвертировать", command=self.launch_converter, width=50, height=2, bg="#e1e1e1").pack(pady=10)
        tk.Canvas(self, height=2, bd=0, highlightthickness=0, bg="#ffffff").pack(fill=tk.X, padx=50, pady=20)
        tk.Label(self, text="Green Mask", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        mask_text = (
            "Магический инструмент для создания маски, подходящей для Skinned-конвертера. "
            "Используйте зелёный скин целевой детали (обычно текстура с индексом _4)."
        )
        tk.Label(self, text=mask_text, font=("Arial", 10), justify=tk.LEFT, wraplength=420).pack(pady=5, padx=20)
        tk.Button(self, text="Создать маску", command=self.launch_masker, width=50, height=2, bg="#d1ffd1").pack(pady=10)
        tk.Label(self, text="v1.0", font=("Arial", 8), fg="gray").pack(side=tk.BOTTOM, pady=10)

if __name__ == "__main__":
    app = App()
    app.mainloop()