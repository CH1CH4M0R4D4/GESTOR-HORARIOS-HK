import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from views.login_view import LoginView
from controllers.auth_controller import AuthController
from version import VERSION, get_footer, get_version_string


def main():
    root = tk.Tk()
    root.title("Gestor de Horarios HK")
    root.geometry("1200x750")
    root.minsize(1000, 650)
    root.configure(background="#0F0808")
    root.resizable(True, True)

    view = LoginView(root)
    controller = AuthController(view)
    root.mainloop()


if __name__ == "__main__":
    main()