
"""
Almacenamiento y validación segura de archivos JSON.
"""

import copy
import json
import os
import tempfile


def _validar_datos(datos, estructura_esperada, ruta):
    """Valida la estructura general del JSON sin alterar sus datos."""

    if not isinstance(datos, dict):
        raise ValueError(
            f"El archivo '{ruta}' debe contener un objeto JSON."
        )

    for clave, valor_inicial in estructura_esperada.items():
        if clave not in datos:
            raise ValueError(
                f"Falta la clave obligatoria '{clave}' en '{ruta}'."
            )

        if isinstance(valor_inicial, list):
            if not isinstance(datos[clave], list):
                raise ValueError(
                    f"La clave '{clave}' de '{ruta}' debe contener una lista."
                )

    return datos


def cargar_json(ruta, estructura_esperada):
    """
    Carga y valida un JSON.

    Si no existe, crea el archivo con la estructura inicial.
    Si existe pero es inválido, informa del error sin sobrescribirlo.
    """

    if not os.path.exists(ruta):
        datos_iniciales = copy.deepcopy(estructura_esperada)
        guardar_json(ruta, datos_iniciales, estructura_esperada)
        return datos_iniciales

    try:
        with open(ruta, 'r', encoding='utf-8') as archivo:
            datos = json.load(archivo)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"El archivo JSON '{ruta}' está corrupto o mal formado."
        ) from error

    return _validar_datos(datos, estructura_esperada, ruta)


def guardar_json(ruta, datos, estructura_esperada):
    """
    Guarda un JSON mediante escritura temporal y reemplazo atómico.
    """

    _validar_datos(datos, estructura_esperada, ruta)

    directorio = os.path.dirname(os.path.abspath(ruta))
    nombre = os.path.basename(ruta)

    os.makedirs(directorio, exist_ok=True)

    archivo_temporal = None

    try:
        descriptor, archivo_temporal = tempfile.mkstemp(
            prefix=f".{nombre}.",
            suffix=".tmp",
            dir=directorio
        )

        with os.fdopen(
            descriptor, 'w', encoding='utf-8'
        ) as archivo:
            json.dump(
                datos,
                archivo,
                ensure_ascii=False,
                indent=2
            )
            archivo.flush()
            os.fsync(archivo.fileno())

        os.replace(archivo_temporal, ruta)
        archivo_temporal = None

    finally:
        if archivo_temporal is not None:
            try:
                os.remove(archivo_temporal)
            except FileNotFoundError:
                pass
