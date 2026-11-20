"""Genera auth_users.json local con contraseñas almacenadas como hash.

Muestra asteriscos mientras se escribe. Compatible con Windows (incluido
PowerShell/terminal de VS Code) y terminales POSIX.
"""

import hashlib
import json
import secrets
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
AUTH_FILE = BASE_DIR / "auth_users.json"
ITERATIONS = 600_000

USERS = {
    "Gerente General": "Gerencia",
    "Subgerente": "Gerencia",
    "Recursos Humanos": "Recursos Humanos",
    "Asistente de gerencia": "Asistente",
}


def read_password(prompt):
    """Lee una contraseña mostrando *; no imprime los caracteres reales."""
    print(prompt, end="", flush=True)
    chars = []

    if sys.platform == "win32":
        import msvcrt

        while True:
            char = msvcrt.getwch()
            if char in ("\r", "\n"):
                print()
                return "".join(chars)
            if char == "\003":  # Ctrl+C
                raise KeyboardInterrupt
            if char in ("\b", "\x7f"):
                if chars:
                    chars.pop()
                    print("\b \b", end="", flush=True)
                continue
            if char in ("\x00", "\xe0"):
                # Consumir la segunda parte de teclas especiales (flechas, etc.).
                msvcrt.getwch()
                continue
            if char.isprintable():
                chars.append(char)
                print("*", end="", flush=True)
    else:
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            while True:
                char = sys.stdin.read(1)
                if char in ("\r", "\n"):
                    print()
                    return "".join(chars)
                if char == "\x03":
                    raise KeyboardInterrupt
                if char in ("\x7f", "\b"):
                    if chars:
                        chars.pop()
                        print("\b \b", end="", flush=True)
                    continue
                if char.isprintable():
                    chars.append(char)
                    print("*", end="", flush=True)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def main():
    users = {}
    print("Configuración local de usuarios del Gestor de Horarios HK")
    print("Escriba una contraseña nueva para cada usuario.")
    print("Los caracteres se mostrarán como asteriscos (*).\n")

    for username, role in USERS.items():
        while True:
            password = read_password(f"Nueva contraseña para {username}: ")
            confirm = read_password("Repita la contraseña: ")
            if len(password) < 12:
                print("Use al menos 12 caracteres.\n")
            elif password != confirm:
                print("Las contraseñas no coinciden. Inténtelo de nuevo.\n")
            else:
                break

        salt = secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, ITERATIONS
        )
        users[username] = {
            "rol": role,
            "salt": salt.hex(),
            "password_hash": digest.hex(),
            "iterations": ITERATIONS,
        }

    AUTH_FILE.write_text(
        json.dumps({"users": users}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\nConfiguración creada en: {AUTH_FILE}")
    print("Mantenga auth_users.json fuera de Git y guarde una copia segura.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nOperación cancelada. No se completó la configuración.")
