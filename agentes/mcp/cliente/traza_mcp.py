"""Genera un diagrama Mermaid y métricas a partir del JSONL de espia.py."""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean


def analizar(ruta_jsonl: Path) -> tuple[str, dict]:
    pendientes = {}
    latencias = defaultdict(list)
    mensajes = volumen = tokens_catalogo = 0
    lineas = [
        "sequenceDiagram",
        "    autonumber",
        "    participant H as Agente (host MCP)",
        "    participant S as Servidor MCP sancamilo",
    ]
    with ruta_jsonl.open(encoding="utf-8") as traza:
        for linea in traza:
            if not linea.strip():
                continue
            evento = json.loads(linea)
            mensajes += 1
            volumen += evento["bytes"]
            msg = evento["msg"]
            identificador = msg.get("id")
            tiempo = evento["t_ms"]
            if evento["dir"] == "host->servidor" and "method" in msg:
                metodo = msg["method"]
                if identificador is not None:
                    pendientes[identificador] = (metodo, tiempo)
                params = msg.get("params") or {}
                detalle = {"tools/call": "name", "resources/read": "uri"}.get(metodo)
                etiqueta = f"{metodo} {params.get(detalle, '')}".strip()
                etiqueta = re.sub(r"[#;]", lambda signo: f"#{ord(signo[0])};", etiqueta)
                lineas.append(f"    H->>S: {' '.join(etiqueta.split())}")
            elif evento["dir"] == "servidor->host" and "id" in msg and "method" not in msg:
                peticion = pendientes.pop(identificador, None)
                if peticion:
                    metodo, inicio = peticion
                    latencias[metodo].append(tiempo - inicio)
                else:
                    metodo = "respuesta sin petición"
                resultado = msg.get("result") or {}
                if "error" in msg:
                    lineas.append("    S--xH: error JSON-RPC")
                elif resultado.get("isError"):
                    lineas.append("    S--xH: error (isError=true)")
                elif metodo == "tools/list" and "tools" in resultado:
                    herramientas = resultado["tools"]
                    tokens_catalogo = round(len(json.dumps(herramientas, ensure_ascii=False)) / 4)
                    lineas.append(f"    S-->>H: {len(herramientas)} herramientas (~{tokens_catalogo} tokens)")
                else:
                    lineas.append(f"    S-->>H: resultado ({resultado.get('resultType', 'ok')})")
    return "\n".join(lineas) + "\n", {
        "mensajes": mensajes,
        "bytes": volumen,
        "latencia_media_ms": {metodo: round(mean(valores), 2) for metodo, valores in latencias.items()},
        "tokens_catalogo_aprox": tokens_catalogo,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traza", type=Path)
    parser.add_argument("-o", "--salida", type=Path)
    args = parser.parse_args()
    salida = args.salida or args.traza.with_name("mcp_secuencia.mmd")
    diagrama, metricas = analizar(args.traza)
    salida.write_text(diagrama, encoding="utf-8")
    print(f"Diagrama generado en {salida}")
    print("Métricas:", json.dumps(metricas, ensure_ascii=False))


if __name__ == "__main__":
    main()
