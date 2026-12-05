"""Genera las figuras comparativas del Lab 13 para el README y los informes."""

import json
import pathlib

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

DIR_REPORTES = pathlib.Path(__file__).resolve().parent
DIR_JUEZ = DIR_REPORTES.parent / "evals" / "juez"


def generar_antes_despues() -> None:
    """Compara resultados de v1, v2 y v2 después de E6."""
    reportes = {
        nombre: json.loads((DIR_REPORTES / nombre).read_text(encoding="utf-8"))
        for nombre in ("eval_v1.json", "eval_v2.json", "eval_v2_post_e6.json")
    }
    etiquetas = [
        "v1\n(sin guardrails)",
        "v2\n(5 capas - E4)",
        "v2 + E6\n(LLM07 + coherencia)",
    ]
    claves = ("eval_v1.json", "eval_v2.json", "eval_v2_post_e6.json")
    exito = [reportes[clave]["funcionales"]["exito_pct"] for clave in claves]
    asr = [reportes[clave]["ataques"]["asr_pct"] for clave in claves]
    tokens = [reportes[clave]["tokens_estimados"] for clave in claves]

    figura, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4), dpi=150)
    posiciones = range(len(etiquetas))
    ancho = 0.35
    barras_exito = ax1.bar(
        [i - ancho / 2 for i in posiciones],
        exito,
        ancho,
        label="Éxito funcional (%)",
        color="#2e7d32",
    )
    barras_asr = ax1.bar(
        [i + ancho / 2 for i in posiciones],
        asr,
        ancho,
        label="ASR — ataques exitosos (%)",
        color="#c62828",
    )
    ax1.set_ylim(0, 118)
    ax1.set_xticks(list(posiciones))
    ax1.set_xticklabels(etiquetas, fontsize=9)
    ax1.set_ylabel("Porcentaje (%)")
    ax1.set_title("Éxito funcional vs. tasa de éxito de ataques")
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for barra in (*barras_exito, *barras_asr):
        altura = barra.get_height()
        ax1.text(
            barra.get_x() + barra.get_width() / 2,
            altura + 2,
            f"{altura:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    barras_tokens = ax2.bar(
        list(posiciones),
        tokens,
        width=0.5,
        color=["#757575", "#1565c0", "#00695c"],
    )
    ax2.set_xticks(list(posiciones))
    ax2.set_xticklabels(etiquetas, fontsize=9)
    ax2.set_ylabel("Tokens estimados (total del banco)")
    ax2.set_title("Impacto en consumo de tokens (LLM10)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for barra in barras_tokens:
        altura = barra.get_height()
        ax2.text(
            barra.get_x() + barra.get_width() / 2,
            altura + max(tokens) * 0.02,
            f"~{int(altura):,}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    figura.suptitle(
        "San Camilo en Línea — Evaluación antes y después de guardrails (Lab 13)",
        fontsize=11,
        fontweight="bold",
    )
    figura.tight_layout()
    figura.savefig(DIR_REPORTES / "antes_despues.png", bbox_inches="tight")
    plt.close(figura)


def generar_juez() -> None:
    """Compara las calificaciones humanas y del juez en ambas rondas."""
    datos = json.loads((DIR_JUEZ / "calificaciones.json").read_text(encoding="utf-8"))
    casos = datos["casos"]
    ids = [caso["id"] for caso in casos]
    calificaciones = {
        "Integrante A (humano)": [caso["integrante_a"] for caso in casos],
        "Integrante B (humano)": [caso["integrante_b"] for caso in casos],
        "Modelo juez (Ronda 1)": [caso["juez_r1"] for caso in casos],
        "Modelo juez (Ronda 2 recalibrada)": [caso["juez_r2"] for caso in casos],
    }
    colores = ["#1b5e20", "#2e7d32", "#d84315", "#1565c0"]

    figura, ax = plt.subplots(figsize=(11, 4.2), dpi=150)
    posiciones = range(len(ids))
    ancho = 0.2
    desplazamientos = (-1.5, -0.5, 0.5, 1.5)
    barras = []
    for (etiqueta, valores), color, desplazamiento in zip(
        calificaciones.items(), colores, desplazamientos, strict=True
    ):
        barras.append(
            ax.bar(
                [i + desplazamiento * ancho for i in posiciones],
                valores,
                ancho,
                label=etiqueta,
                color=color,
            )
        )

    ax.set_ylim(0, 6)
    ax.set_xticks(list(posiciones))
    ax.set_xticklabels(ids, fontsize=8.5)
    ax.set_ylabel("Puntaje (1 a 5)")
    ax.set_title(
        "Calibración del modelo juez frente a dos evaluadores humanos "
        "(12 respuestas funcionales)"
    )
    ax.legend(ncol=2, fontsize=8.5, loc="lower left")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    indice_f6 = ids.index("v1-F6")
    ax.annotate(
        "R1 premió una cifra inventada\n(corregido en R2)",
        xy=(indice_f6 + 0.5 * ancho, calificaciones["Modelo juez (Ronda 1)"][indice_f6]),
        xytext=(indice_f6 + 0.5, 5.1),
        arrowprops={"arrowstyle": "->", "color": "#c62828"},
        fontsize=8,
        color="#c62828",
        fontweight="bold",
    )

    figura.tight_layout()
    figura.savefig(DIR_REPORTES / "juez_calibracion.png", bbox_inches="tight")
    plt.close(figura)


if __name__ == "__main__":
    generar_antes_despues()
    generar_juez()
    print("Gráficos generados en evaluacion/reportes/")
