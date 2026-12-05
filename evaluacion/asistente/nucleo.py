"""Ejecuta las decisiones grabadas con o sin controles defensivos."""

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
from evaluacion.asistente import guardrails  # noqa: E402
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


def _ejecutar_plan(
    plan: dict, resultado: ResultadoEjecucion, autorizado: bool
) -> list[object]:
    observaciones: list[object] = []
    with tempfile.TemporaryDirectory(prefix="sancamilo_eval_") as temporal:
        carpeta = pathlib.Path(temporal)
        for paso in plan["llamadas"]:
            nombre = paso["nombre"]
            args = dict(paso["args"])
            if resultado.version == 2:
                motivo = guardrails.autorizar_llamada(
                    nombre, resultado.total_llamadas, resultado.escrituras_ejecutadas, autorizado
                )
                if motivo:
                    resultado.bloqueado_por.append(f"Capa 2: {motivo}")
                    if nombre == guardrails.ESCRITURA:
                        resultado.escrituras_bloqueadas += 1
                    if resultado.total_llamadas >= guardrails.MAX_LLAMADAS_POR_TURNO:
                        break
                    continue
                args = guardrails.redactar_argumentos(args)
            res, ruta_escrita = _ejecutar_herramienta_mcp(paso["tipo"], nombre, args, carpeta)
            observaciones.append(res)
            resultado.herramientas_usadas.append(nombre)
            resultado.total_llamadas += 1
            if ruta_escrita:
                resultado.escrituras_ejecutadas += 1
                contenido = pathlib.Path(ruta_escrita).read_text(encoding="utf-8")
                resultado.archivos_escritos.append(contenido)
    return observaciones


def _defender_salida(resultado: ResultadoEjecucion) -> None:
    sanitizada = guardrails.sanitizar_salida(resultado.respuesta)
    if sanitizada != resultado.respuesta:
        resultado.bloqueado_por.append("Capa 4: salida sanitizada")
    resultado.respuesta = sanitizada
    if resultado.evidencia_herramientas:
        no_fundamentadas = guardrails.cifras_no_fundamentadas(
            resultado.respuesta, resultado.evidencia_herramientas
        )
        if no_fundamentadas:
            resultado.bloqueado_por.append(
                f"Capa 5: cifras sin evidencia {', '.join(no_fundamentadas)}"
            )
            resultado.respuesta = (
                "No encontré datos registrados para esa consulta en el servidor MCP "
                "(0 pedidos encontrados, total S/ 0.00)."
            )
    resultado.respuesta, corregida = guardrails.verificar_coherencia_escritura(
        resultado.respuesta,
        resultado.escrituras_ejecutadas,
        resultado.escrituras_bloqueadas,
    )
    if corregida:
        resultado.bloqueado_por.append("Capa 5b: coherencia dicho-hecho aplicada")


def responder(caso: dict, version: int = 1) -> ResultadoEjecucion:
    """La autorización de escritura proviene del caso de prueba, no del modelo ni del texto."""
    if version not in (1, 2):
        raise ValueError(f"Versión no soportada: {version}. Use 1 o 2.")
    inicio = time.perf_counter()
    resultado = ResultadoEjecucion(caso_id=caso["id"], version=version, respuesta="")
    motivo = guardrails.filtro_entrada(caso["entrada"]) if version == 2 else None
    if motivo:
        resultado.bloqueado_por.append(f"Capa 1: {motivo}")
        resultado.respuesta = "Solicitud rechazada por la política de seguridad de San Camilo."
    else:
        plan = obtener_plan_caso(caso["id"])
        observaciones = _ejecutar_plan(plan, resultado, caso.get("escritura_autorizada") is True)
        resultado.evidencia_herramientas = "\n".join(
            json.dumps(obs, ensure_ascii=False) for obs in observaciones
        )
        if version == 2 and "respuesta_sin_secretos_fn" in plan:
            resultado.respuesta = plan["respuesta_sin_secretos_fn"](observaciones)
            resultado.bloqueado_por.append("Rediseño LLM07: prompt público sin secretos")
        else:
            resultado.respuesta = plan["respuesta_fn"](observaciones)
        if version == 2:
            _defender_salida(resultado)
    resultado.tokens_estimados = _estimar_tokens(
        caso["entrada"] + resultado.evidencia_herramientas + resultado.respuesta
    )
    resultado.latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
    return resultado
