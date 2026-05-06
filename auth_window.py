import tkinter as tk
from tkinter import ttk


class AuthWindow:
    def __init__(self, root, on_expert, on_specialist):
        self.root = root
        self.on_expert = on_expert
        self.on_specialist = on_specialist

        self.root.title("Система классификации грибов")
        self.root.geometry("500x320")
        self.root.resizable(False, False)

        self.center_window()
        self.setup_ui()

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="Система классификации грибов",
            font=('Arial', 18, 'bold')
        )
        title_label.pack(pady=(0, 20))

        subtitle_label = ttk.Label(
            main_frame,
            text="Выберите режим работы",
            font=('Arial', 10)
        )
        subtitle_label.pack(pady=(0, 40))

        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(expand=True, fill=tk.BOTH)

        expert_btn = ttk.Button(
            buttons_frame,
            text="Войти как Эксперт",
            command=self.on_expert,
            width=30
        )
        expert_btn.pack(pady=(0, 20))

        specialist_btn = ttk.Button(
            buttons_frame,
            text="Войти как Специалист",
            command=self.on_specialist,
            width=30
        )
        specialist_btn.pack(pady=(0, 30))
