"""
Backend del patio: sirve index.html y expone la logica de patio.py como API JSON.

Usa solo la libreria estandar (http.server), asi no hay nada que instalar el dia
de la sustentacion.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from patio import Contenedor, patio_de_ejemplo

AQUI = Path(__file__).parent
PUERTO = 8000

patio = patio_de_ejemplo()
consecutivo = 100


class Handler(BaseHTTPRequestHandler):
    def responder(self, cuerpo, codigo=200, tipo="application/json"):
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.responder((AQUI / "index.html").read_bytes(),
                           tipo="text/html; charset=utf-8")
        elif self.path == "/api/estado":
            self.responder({"ok": True, "estado": patio.a_dict()})
        else:
            self.responder({"ok": False, "error": "ruta no encontrada"}, 404)

    def do_POST(self):
        global patio, consecutivo
        largo = int(self.headers.get("Content-Length", 0))
        cuerpo = json.loads(self.rfile.read(largo) or "{}")
        bitacora = []

        try:
            if self.path == "/api/descargar":
                codigo = (cuerpo.get("codigo") or "").strip().upper()
                if not codigo:
                    consecutivo += 1
                    codigo = f"MSKU{consecutivo}"
                destino = cuerpo.get("destino") or "Panama"
                bahia = int(cuerpo.get("bahia", 1)) - 1
                bitacora = [patio.descargar(Contenedor(codigo, destino), bahia)]

            elif self.path == "/api/despachar":
                codigo = (cuerpo.get("codigo") or "").strip().upper()
                if not codigo:
                    raise ValueError("Escribe el codigo del contenedor a despachar")
                bitacora = patio.despachar(codigo)

            elif self.path == "/api/reiniciar":
                patio = patio_de_ejemplo()
                consecutivo = 100
                bitacora = ["--- patio reiniciado ---"]

            else:
                self.responder({"ok": False, "error": "ruta no encontrada"}, 404)
                return

        except (ValueError, IndexError, OverflowError, RuntimeError) as error:
            self.responder({"ok": False, "error": str(error),
                            "estado": patio.a_dict()}, 400)
            return

        self.responder({"ok": True, "bitacora": bitacora, "estado": patio.a_dict()})

    def log_message(self, *_):
        pass  # sin ruido en la consola durante la sustentacion


if __name__ == "__main__":
    print(f"Patio de contenedores en http://localhost:{PUERTO}  (Ctrl+C para parar)")
    HTTPServer(("localhost", PUERTO), Handler).serve_forever()
