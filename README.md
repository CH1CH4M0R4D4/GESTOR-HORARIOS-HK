# Gestor de Horarios HK

Aplicación de escritorio desarrollada en Python con interfaz gráfica Tkinter. El proyecto organiza el código en controladores, modelos y vistas, utiliza recursos gráficos en `assets/` y almacena los datos operativos en archivos JSON locales.

## Requisitos

- Python instalado.
- Tkinter disponible en la instalación de Python.
- Pillow (ver `requirements.txt`).

## Preparación

1. Clona o descarga el repositorio.
2. (Recomendado) Crea un entorno virtual:

   ```bash
   python -m venv .venv
   ```

3. Activa el entorno virtual:

   **Windows PowerShell:**

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   **Windows CMD:**

   ```cmd
   .venv\Scripts\activate.bat
   ```

4. Instala las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Ejecuta la aplicación desde la carpeta raíz:

   ```bash
   python main.py
   ```

## Datos locales

Los archivos `data/*.json` se mantienen fuera del repositorio para no publicar información real de empleados ni horarios. La aplicación crea la carpeta de datos cuando sea necesario. Si la aplicación requiere archivos JSON iniciales con una estructura específica, créalos localmente o incorpora plantillas ficticias revisadas, sin datos personales.

## Estructura principal

- `assets/`: imágenes e iconos de la interfaz.
- `controllers/`: controladores de la aplicación.
- `models/`: modelos y persistencia JSON.
- `views/`: ventanas y componentes de interfaz.
- `data/`: datos operativos locales (no versionados).
- `main.py`: punto de entrada.
- `utils.py`: utilidades compartidas.
- `version.py`: información de versión.

## Seguridad

## Autenticación

El sistema utiliza credenciales locales almacenadas en `auth_users.json`. Las contraseñas se guardan mediante hashes PBKDF2-HMAC-SHA256 con sal individual.

Para configurar los usuarios por primera vez, ejecuta:

```bash
python setup_auth.py
```

El asistente solicitará una contraseña nueva para cada usuario y mostrará asteriscos mientras se escribe.

El archivo `auth_users.json` se mantiene local y está excluido del repositorio mediante `.gitignore`.

## Seguridad

- No publiques `auth_users.json`.
- No publiques contraseñas, claves ni datos personales.
- Mantén el repositorio privado.
- Los archivos reales de empleados y horarios permanecen fuera del repositorio.
- No compartas las credenciales de acceso.
- No agregues archivos `.env`, contraseñas, claves, exportaciones reales de empleados ni horarios reales al repositorio.