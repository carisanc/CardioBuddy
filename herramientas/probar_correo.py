"""Envía un correo de prueba con la configuración del .env.

Uso:  python herramientas/probar_correo.py destino@correo.com
Si falla, muestra el error real (clave incorrecta, puerto bloqueado, etc.).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
from app.entorno import RAIZ, cargar_env  # noqa: E402

cargar_env()
from app.correo import enviar_o_fallar, modo  # noqa: E402

if len(sys.argv) != 2 or "@" not in sys.argv[1]:
    sys.exit("Uso: python herramientas/probar_correo.py destino@correo.com")

print(f"Archivo .env: {'encontrado' if (RAIZ / '.env').is_file() else 'NO encontrado en ' + str(RAIZ)}")
print(f"Modo de correo: {modo()}")
if modo() == "simulado":
    sys.exit("Falta configurar CB_RESEND_API_KEY o CB_SMTP_HOST en el archivo .env (ver README).")
try:
    enviar_o_fallar(sys.argv[1], "CardioBuddy: correo de prueba",
                    "Si lees esto, el aviso por correo de CardioBuddy está funcionando.")
    print(f"OK: correo enviado a {sys.argv[1]}. Revisa también la carpeta de spam.")
except Exception as e:
    sys.exit(f"ERROR: {type(e).__name__}: {e}")
