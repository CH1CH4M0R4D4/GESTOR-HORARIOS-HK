# ── Semantic Versioning — Gestor de Horarios HK ──────────────
# Formato: MAJOR.MINOR.PATCH
# MAJOR — cambio grande incompatible con versión anterior
# MINOR — nueva funcionalidad compatible
# PATCH — corrección de errores

VERSION       = "1.0.0"
APP_NAME      = "Gestor de Horarios HK"
EMPRESA       = "Hiperkosto S.A.S"
SLOGAN        = "¡Creciendo y sirviendo cada día más!"
AUTOR         = "CH1CH4_M0R4D4"
FECHA_RELEASE = "2026-08-04"

def get_version_string():
    """Retorna la versión completa como string."""
    return f"{APP_NAME} v{VERSION}"

def get_footer():
    """Retorna el texto del footer."""
    return f"© {FECHA_RELEASE[:4]} {EMPRESA} | powered by: {AUTOR}"