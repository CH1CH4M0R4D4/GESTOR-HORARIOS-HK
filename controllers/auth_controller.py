"""Controlador de autenticación con credenciales locales protegidas.

Las contraseñas no se guardan en el código fuente. La configuración local
se genera con setup_auth.py y se excluye del repositorio mediante .gitignore.
"""

import hashlib
import hmac
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
AUTH_FILE = BASE_DIR / "auth_users.json"


class AuthController:
    def __init__(self, view):
        self.view = view
        self.view.controller = self
        self.view.btn_login.configure(command=self.verificar)
        self.view.pass_entry.bind("<Return>", lambda event: self.verificar())

    def _cargar_usuarios(self):
        try:
            with AUTH_FILE.open("r", encoding="utf-8") as archivo:
                data = json.load(archivo)
            return data.get("users", {})
        except (OSError, json.JSONDecodeError):
            return None

    @staticmethod
    def _validar_password(password, datos):
        try:
            salt = bytes.fromhex(datos["salt"])
            esperado = bytes.fromhex(datos["password_hash"])
            iterations = int(datos.get("iterations", 600_000))
            calculado = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), salt, iterations
            )
            return hmac.compare_digest(calculado, esperado)
        except (KeyError, TypeError, ValueError):
            return False

    def verificar(self):
        usuario = self.view.user_var.get()
        password = self.view.pass_var.get()

        if not usuario:
            self.view.error_var.set("Por favor, seleccione un usuario")
            return

        usuarios = self._cargar_usuarios()
        if usuarios is None:
            self.view.error_var.set(
                "No se encontró la configuración local. Ejecute setup_auth.py"
            )
            return

        datos = usuarios.get(usuario)
        if not datos or not self._validar_password(password, datos):
            self.view.error_var.set("Usuario o contraseña incorrectos")
            return

        self.view.error_var.set("")
        rol = datos.get("rol", "")
        self._abrir_panel(usuario, rol)

    def _abrir_panel(self, usuario, rol):
        from views.panel_view import PanelView
        from controllers.panel_controller import PanelController

        from models.horario_model import HorarioModel
        from models.empleado_model import EmpleadoModel

        # Preparar los modelos antes de modificar la pantalla de acceso.
        try:
            horario_model = HorarioModel()
            empleado_model = EmpleadoModel()

        except (OSError, ValueError):
            from tkinter import messagebox

            mensaje = (
                "No fue posible cargar los datos del sistema.\n\n"
                "Verifique los archivos JSON de horarios y empleados "
                "o solicite asistencia técnica."
            )

            self.view.error_var.set(
                "No se pudieron cargar los datos del sistema."
            )

            messagebox.showerror(
                "Error al cargar los datos",
                mensaje,
                parent=self.view.root
            )
            return

        # Los modelos están preparados: ahora se puede cambiar la pantalla.
        for widget in self.view.root.winfo_children():
            widget.destroy()

        panel_view = PanelView(
            self.view.root,
            usuario,
            rol,
            horario_model,
        )

        PanelController(panel_view, horario_model, empleado_model)
