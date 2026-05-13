"""
Módulo: web_ui.py  ─ DEPRECADO
─────────────────────────────────────────────────────────────────
La interfaz web fue migrada a archivos estáticos:

  templates/index.html          → estructura HTML
  static/css/styles.css         → estilos (incluye tema claro/oscuro)
  static/js/app.js              → lógica de cliente

Este módulo queda solo por compatibilidad de imports antiguos.
No se utiliza en `app.py`.
"""

import warnings

warnings.warn(
    "web_ui.py está deprecado. Usa templates/index.html + static/.",
    DeprecationWarning,
    stacklevel=2,
)

# Stub vacío por si algún test antiguo lo importa.
HTML_TEMPLATE = ""
