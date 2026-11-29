"""Reenvía stdio sin modificarlo y registra cada mensaje JSON-RPC en JSONL."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import threading


def registrar_trafico(archivo: Path, bloqueo: threading.Lock, direccion: str, linea: bytes) -> None:
    """Guarda una línea JSON-RPC sin escribir información auxiliar en stdout."""
    try:
        mensaje = json.loads(linea.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        mensaje = {"linea_no_json": linea.decode("utf-8", errors="replace").rstrip()}

    evento = {
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "direccion": direccion,
        "mensaje": mensaje,
    }
    with bloqueo, archivo.open("a", encoding="utf-8") as salida:
        salida.write(json.dumps(evento, ensure_ascii=False) + "\n")


def reenviar(origen, destino, direccion: str, archivo: Path, bloqueo: threading.Lock) -> None:
    """Copia bytes entre extremos y conserva el límite de cada mensaje por línea."""
    try:
        while True:
            linea = origen.readline()
            if not linea:
                break
            registrar_trafico(archivo, bloqueo, direccion, linea)
            destino.write(linea)
            destino.flush()
    except (BrokenPipeError, OSError):
        # El otro extremo puede cerrar primero al terminar la sesión MCP.
        pass
    finally:
        if destino is not sys.stdout.buffer:
            try:
                destino.close()
            except OSError:
                pass


def main() -> int:
    if len(sys.argv) < 2:
        print("Uso: espia.py COMANDO [ARGUMENTOS...]", file=sys.stderr)
        return 2

    ruta_traza = os.environ.get("ECORECICLA_MCP_TRAZA")
    if not ruta_traza:
        print("Falta ECORECICLA_MCP_TRAZA para registrar JSON-RPC.", file=sys.stderr)
        return 2

    archivo = Path(ruta_traza)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    bloqueo = threading.Lock()

    try:
        servidor = subprocess.Popen(
            sys.argv[1:],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=None,
            bufsize=0,
        )
    except OSError as error:
        print(f"No se pudo iniciar el servidor MCP: {error}", file=sys.stderr)
        return 127

    assert servidor.stdin is not None and servidor.stdout is not None
    cliente_a_servidor = threading.Thread(
        target=reenviar,
        args=(sys.stdin.buffer, servidor.stdin, "cliente->servidor", archivo, bloqueo),
        daemon=True,
    )
    servidor_a_cliente = threading.Thread(
        target=reenviar,
        args=(servidor.stdout, sys.stdout.buffer, "servidor->cliente", archivo, bloqueo),
        daemon=True,
    )
    cliente_a_servidor.start()
    servidor_a_cliente.start()

    try:
        cliente_a_servidor.join()
        servidor_a_cliente.join()
    finally:
        if servidor.poll() is None:
            servidor.terminate()
        try:
            return servidor.wait(timeout=5)
        except subprocess.TimeoutExpired:
            servidor.kill()
            return servidor.wait()


if __name__ == "__main__":
    raise SystemExit(main())
