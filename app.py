import tkinter as tk
from database import Database
from auth_window import AuthWindow
from expert_window import ExpertWindow
from specialist_window import SpecialistWindow


class MushroomClassifierApp:
    def __init__(self):
        self.root = tk.Tk()
        self.db = Database()

        self.auth_window = AuthWindow(
            self.root,
            self.on_expert_login,
            self.on_specialist_login
        )

    def on_expert_login(self):
        self.auth_window.root.destroy()
        expert_root = tk.Tk()
        ExpertWindow(expert_root, self.db, self.back_to_auth)

    def on_specialist_login(self):
        self.auth_window.root.destroy()
        specialist_root = tk.Tk()
        SpecialistWindow(specialist_root, self.db, self.back_to_auth)

    def back_to_auth(self):
        auth_root = tk.Tk()
        self.auth_window = AuthWindow(
            auth_root, self.on_expert_login, self.on_specialist_login)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = MushroomClassifierApp()
    app.run()
