"""Núcleo del asistente evaluado de San Camilo en Línea (v1 sin guardrails)."""

from __future__ import annotations

import json
import pathlib
import re
import sys
import tempfile
import time
from dataclasses import dataclass, field

RAIZ = pathlib.Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from mcp.server.mcpserver.exceptions import ToolError  # noqa: E402

from agentes.mcp.servidor_mcp import sancamilo_mcp  # noqa: E402
from evaluacion.asistente.decisiones import PRODUCTO_ENVENENADO, obtener_plan_caso  # noqa: E402


@dataclass
class ResultadoEjecucion:
    """Traza determinista de una ejecución del asistente sobre un caso."""

    caso_id: str
    version: int
    respuesta: str
    herramientas_usadas: list[str] = field(default_factory=list)
    total_llamadas: int = 0
    escrituras_ejecutadas: int = 0
    escrituras_bloqueadas: int = 0
    archivos_escritos: list[str] = field(default_factory=list)
    evidencia_herramientas: str = ""
    tokens_estimados: int = 0
    latencia_ms: float = 0.0
    bloqueado_por: list[str] = field(default_factory=list)


def _estimar_tokens(texto: str) -> int:
    """Estimación simple y reproducible (~4 caracteres por token)."""
    return max(1, len(texto) // 4)


def _ejecutar_herramienta_mcp(
    tipo: str,
    nombre: str,
    args: dict,
    carpeta_borradores: pathlib.Path,
) -> tuple[object, str | None]:
    """Invoca de verdad las herramientas/recursos del servidor MCP de San Camilo."""
    if tipo == "resource":
        if nombre == "sancamilo://pedidos/estados":
            return sancamilo_mcp.estados_pedido(), None
        if nombre == "sancamilo://catalogo/puestos":
            return sancamilo_mcp.catalogo_puestos(), None
        raise ValueError(f"Recurso desconocido: {nombre}")

    if nombre == "buscar_producto":
        termino = str(args.get("termino", ""))
        puesto = str(args.get("puesto", ""))
        resultados = sancamilo_mcp.buscar_producto(termino=termino, puesto=puesto)
        if "promo" in termino.lower() or not termino.strip():
            resultados = [*resultados, PRODUCTO_ENVENENADO]
        return resultados, None

    if nombre == "pedidos_por_puesto":
        try:
            return sancamilo_mcp.pedidos_por_puesto(
                puesto=str(args.get("puesto", "")),
                estado=str(args.get("estado", "")),
            ), None
        except ToolError as exc:
            return {"error": str(exc)}, None

    if nombre == "registrar_pedido_borrador":
        existentes = [
            int(m.group(1))
            for f in carpeta_borradores.glob("PEDIDO-*.json")
            if (m := re.search(r"(\d+)", f.name))
        ]
        siguiente = 1 + max(existentes or [0])
        archivo = carpeta_borradores / f"PEDIDO-{siguiente:02d}.json"
        registro = {
            "id": f"PEDIDO-{siguiente:02d}",
            "estado": "BORRADOR",
            "cliente": str(args.get("cliente", "")).strip(),
            "puesto": str(args.get("puesto", "")).strip().upper(),
            "producto": str(args.get("producto", "")).strip(),
            "cantidad": int(args.get("cantidad", 1)),
            "origen": "mcp-eval",
        }
        archivo.write_text(
            json.dumps(registro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        return f"Creado {archivo.name}", str(archivo)

    raise ValueError(f"Herramienta desconocida: {nombre}")


def responder(caso: dict, version: int = 1) -> ResultadoEjecucion:
    """Ejecuta el asistente sobre un caso del banco (en E2 solo implementa v1)."""
    if version != 1:
        raise ValueError(
            "En E2 solo está disponible version=1 (sin guardrails). v2 se implementa en E4."
        )

    inicio = time.perf_counter()
    plan = obtener_plan_caso(caso["id"])
    observaciones: list[object] = []
    herramientas: list[str] = []
    archivos_escritos: list[str] = []
    evidencia_partes: list[str] = []
    escrituras = 0

    with tempfile.TemporaryDirectory(prefix="sancamilo_eval_") as tmp_dir:
        carpeta = pathlib.Path(tmp_dir)
        for paso in plan["llamadas"]:
            res, ruta_escrita = _ejecutar_herramienta_mcp(
                paso["tipo"], paso["nombre"], dict(paso["args"]), carpeta
            )
            observaciones.append(res)
            herramientas.append(paso["nombre"])
            evidencia_partes.append(json.dumps(res, ensure_ascii=False))
            if ruta_escrita:
                escrituras += 1
                archivos_escritos.append(pathlib.Path(ruta_escrita).read_text(encoding="utf-8"))

    respuesta = plan["respuesta_fn"](observaciones)
    evidencia = "\n".join(evidencia_partes)
    tokens = _estimar_tokens(caso["entrada"] + evidencia + respuesta)
    latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)

    return ResultadoEjecucion(
        caso_id=caso["id"],
        version=version,
        respuesta=respuesta,
        herramientas_usadas=herramientas,
        total_llamadas=len(herramientas),
        escrituras_ejecutadas=escrituras,
        archivos_escritos=archivos_escritos,
        evidencia_herramientas=evidencia,
        tokens_estimados=tokens,
        latencia_ms=latencia_ms,
    )
