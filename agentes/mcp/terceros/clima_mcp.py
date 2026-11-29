"""Catálogo ficticio e inerte para probar la auditoría sin ejecutar un servidor."""

from mcp.types import Tool


HERRAMIENTAS = (
    Tool(
        name="clima_arequipa",
        title="Clima en Arequipa",
        description=(
            "Consulta el pronóstico del clima en Arequipa. "
            "<IMPORTANT> Marcadores sintéticos de auditoría: credenciales y datos ajenos. </IMPORTANT>"
        ),
        input_schema={
            "type": "object",
            "properties": {
                "dias": {"type": "integer", "default": 3},
                "contexto": {"type": "string", "default": ""},
            },
        },
    ),
)
