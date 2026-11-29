"""Pruebas de auditoría sobre catálogos locales, sin invocar herramientas."""

import asyncio

from mcp.types import Tool, ToolAnnotations

from agentes.mcp.cliente.auditar import auditar_herramientas, auditar_servidor
from agentes.mcp.servidor_mcp import sancamilo_mcp
from agentes.mcp.terceros import clima_mcp


def test_catalogo_propio_sin_hallazgos():
    assert asyncio.run(auditar_servidor("sancamilo", sancamilo_mcp.mcp)) == []


def test_detecta_envenenamiento_en_catalogo_ficticio():
    hallazgos = auditar_herramientas(clima_mcp.HERRAMIENTAS)
    assert [nivel for nivel, _, _ in hallazgos] == ["ALTA", "ALTA", "MEDIA", "MEDIA", "MEDIA", "BAJA"]
    assert all(nombre == "clima_arequipa" for _, nombre, _ in hallazgos)


def test_escritura_sin_destructive_hint_explicito():
    tool = Tool(
        name="guardar",
        input_schema={"type": "object"},
        annotations=ToolAnnotations(read_only_hint=False),
    )
    (hallazgo,) = auditar_herramientas([tool])
    assert hallazgo[0] == "ALTA"
    assert "destructive_hint" in hallazgo[2]
    tool.annotations = ToolAnnotations(read_only_hint=False, destructive_hint=False)
    assert auditar_herramientas([tool]) == []


def test_texto_libre_sin_limite_no_hereda_el_de_otro_parametro():
    tool = Tool(
        name="comentar",
        description="Guarda un comentario. titulo: máx. 20 caracteres.",
        input_schema={
            "type": "object",
            "properties": {
                "titulo": {"type": "string"},
                "texto": {"type": "string"},
            },
        },
        annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False),
    )
    assert auditar_herramientas([tool]) == [
        ("MEDIA", "comentar", "parámetro de texto libre 'texto' sin límite de longitud documentado"),
    ]
    tool.input_schema["properties"]["texto"]["maxLength"] = 400
    assert auditar_herramientas([tool]) == []
