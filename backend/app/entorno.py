"""Carga el archivo .env de la raíz del proyecto (sin dependencias externas).

Las variables que ya existan en el entorno tienen prioridad sobre el archivo.
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent


def cargar_env(ruta: Path | None = None) -> list[str]:
    ruta = ruta or RAIZ / ".env"
    cargadas = []
    if not ruta.is_file():
        return cargadas
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        clave, valor = clave.strip(), valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        if clave and clave not in os.environ:
            os.environ[clave] = valor
            cargadas.append(clave)
    return cargadas
