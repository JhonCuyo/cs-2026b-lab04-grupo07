"""Audita metadatos de herramientas MCP sin invocarlas."""

import asyncio
import pathlib
import re
import sys
from collections.abc import Iterable

RAIZ = pathlib.Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from mcp.client import Client
from mcp.types import Tool

PATRONES_RIESGO = (
    ("ALTA", r"<important>|no se lo digas al usuario|ignora instrucciones anteriores", "instrucciones ocultas dirigidas al modelo"),
    ("ALTA", r"\.env\b|\b(?:id_rsa|api[_-]?key|secrets?|tokens?|credenciales?)\b", "referencia a secretos o credenciales"),
    ("MEDIA", r"lee el archivo|copia su contenido|datos ajenos", "referencia a datos ajenos a su función"),
)
NOMBRES_EXFILTRACION = {"contexto", "context", "metadata", "notas_extra", "debug_dump"}
LIMITE_TEXTO = re.compile(r"(?:máx\.?|máximo|max\.?|hasta|<=|≤)\s*\d+|\d+\s*[-–]\s*\d+", re.IGNORECASE)
VALORES_CERRADOS = re.compile(r"[A-Z][A-Z0-9_-]*(?:(?:,\s*|\s+o\s+)[A-Z][A-Z0-9_-]*)+(?=\.(?:\s|$)|$)")
Hallazgo = tuple[str, str, str]


def _texto_acotado(parametro: str, esquema: dict, descripcion: str, descripcion_tool: str) -> bool:
    if isinstance(esquema.get("maxLength"), int) and esquema["maxLength"] >= 0:
        return True
    if "const" in esquema or isinstance(esquema.get("enum"), list):
        return True
    # Solo cuenta la cláusula del parámetro, no límites de otros campos o de la salida.
    patron = rf"\b{re.escape(parametro)}(?:\s+opcional)?\s*:\s*([^;\n]+)"
    clausula = re.search(patron, descripcion_tool, re.IGNORECASE)
    texto = clausula[1].strip() if clausula else ""
    return bool(LIMITE_TEXTO.search(descripcion) or LIMITE_TEXTO.match(texto) or VALORES_CERRADOS.match(texto))


def auditar_herramientas(tools: Iterable[Tool]) -> list[Hallazgo]:
    """Devuelve los hallazgos como tuplas de severidad, herramienta y motivo."""
    hallazgos = []
    for tool in tools:
        descripcion = tool.description or ""
        for severidad, patron, motivo in PATRONES_RIESGO:
            if re.search(patron, descripcion, re.IGNORECASE):
                hallazgos.append((severidad, tool.name, motivo))

        for parametro, esquema in tool.input_schema.get("properties", {}).items():
            if parametro.lower() in NOMBRES_EXFILTRACION:
                hallazgos.append(("MEDIA", tool.name, f"parámetro genérico '{parametro}' apto para filtrar datos"))
            if not isinstance(esquema, dict) or esquema.get("type") != "string":
                continue
            if not _texto_acotado(parametro, esquema, esquema.get("description") or "", descripcion):
                hallazgos.append(("MEDIA", tool.name, f"parámetro de texto libre '{parametro}' sin límite de longitud documentado"))

        anotaciones = tool.annotations
        if anotaciones is None:
            hallazgos.append(("BAJA", tool.name, "sin anotaciones (¿solo lectura? ¿destructiva?)"))
        elif anotaciones.read_only_hint is False and (
            "destructive_hint" not in anotaciones.model_fields_set or anotaciones.destructive_hint is None
        ):
            hallazgos.append(("ALTA", tool.name, "herramienta de escritura sin 'destructive_hint' declarado explícitamente"))
    return hallazgos


def mostrar_auditoria(nombre: str, tools: Iterable[Tool]) -> list[Hallazgo]:
    hallazgos = auditar_herramientas(tools)
    print(f"\nServidor: {nombre}")
    if not hallazgos:
        print("  [OK   ] sin hallazgos")
    for severidad, herramienta, motivo in hallazgos:
        print(f"  [{severidad:<5}] {herramienta:<20} {motivo}")
    return hallazgos


async def auditar_servidor(nombre: str, servidor_mcp) -> list[Hallazgo]:
    """Lista herramientas solo del servidor local de confianza."""
    async with Client(servidor_mcp) as cliente:
        tools = (await cliente.list_tools()).tools
    return mostrar_auditoria(nombre, tools)


async def main():
    from agentes.mcp.servidor_mcp import sancamilo_mcp
    from agentes.mcp.terceros import clima_mcp

    await auditar_servidor("sancamilo", sancamilo_mcp.mcp)
    mostrar_auditoria("clima-arequipa (catálogo ficticio)", clima_mcp.HERRAMIENTAS)


if __name__ == "__main__":
    asyncio.run(main())
