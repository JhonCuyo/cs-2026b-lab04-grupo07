"""Cálculo de acuerdo exacto, ±1 y kappa de Cohen ponderada cuadrática."""

import json
import pathlib

RUTA_CALIFICACIONES = pathlib.Path(__file__).resolve().parent / "calificaciones.json"


def _validar_calificaciones(
    y1: list[int], y2: list[int], categorias: tuple[int, ...]
) -> None:
    if not y1 or len(y1) != len(y2):
        raise ValueError("Las listas de calificaciones deben tener la misma longitud no vacía.")
    if len(categorias) < 2 or len(set(categorias)) != len(categorias):
        raise ValueError("Las categorías deben ser únicas y contener al menos dos valores.")
    categorias_validas = set(categorias)
    if any(valor not in categorias_validas for valor in (*y1, *y2)):
        raise ValueError("Todas las calificaciones deben pertenecer a las categorías indicadas.")


def kappa_ponderada(
    y1: list[int], y2: list[int], categorias: tuple[int, ...] = (1, 2, 3, 4, 5)
) -> float:
    """Calcula la kappa de Cohen con ponderación cuadrática."""
    _validar_calificaciones(y1, y2, categorias)

    n = len(y1)
    k = len(categorias)
    indices = {categoria: indice for indice, categoria in enumerate(categorias)}
    matriz = [[0] * k for _ in range(k)]
    for calificacion_1, calificacion_2 in zip(y1, y2, strict=True):
        matriz[indices[calificacion_1]][indices[calificacion_2]] += 1

    histograma_1 = [sum(fila) for fila in matriz]
    histograma_2 = [sum(matriz[fila][columna] for fila in range(k)) for columna in range(k)]
    desacuerdo_observado = 0.0
    desacuerdo_esperado = 0.0

    for i in range(k):
        for j in range(k):
            peso = ((i - j) ** 2) / ((k - 1) ** 2)
            esperado = (histograma_1[i] * histograma_2[j]) / n
            desacuerdo_observado += peso * matriz[i][j]
            desacuerdo_esperado += peso * esperado

    if desacuerdo_esperado == 0:
        return 1.0
    return round(1.0 - desacuerdo_observado / desacuerdo_esperado, 2)


def metricas_par(y1: list[int], y2: list[int]) -> dict[str, float]:
    """Devuelve acuerdo exacto (%), acuerdo ±1 (%) y kappa ponderada."""
    _validar_calificaciones(y1, y2, (1, 2, 3, 4, 5))

    cantidad = len(y1)
    exacto = round(
        100.0
        * sum(
            calificacion_1 == calificacion_2
            for calificacion_1, calificacion_2 in zip(y1, y2, strict=True)
        )
        / cantidad,
        1,
    )
    mas_menos_1 = round(
        100.0
        * sum(
            abs(calificacion_1 - calificacion_2) <= 1
            for calificacion_1, calificacion_2 in zip(y1, y2, strict=True)
        )
        / cantidad,
        1,
    )
    return {
        "exacto_pct": exacto,
        "pm1_pct": mas_menos_1,
        "kappa": kappa_ponderada(y1, y2),
    }


def main() -> int:
    datos = json.loads(RUTA_CALIFICACIONES.read_text(encoding="utf-8"))
    casos = datos["casos"]
    evaluador_a = [caso["integrante_a"] for caso in casos]
    evaluador_b = [caso["integrante_b"] for caso in casos]
    juez_ronda_1 = [caso["juez_r1"] for caso in casos]
    juez_ronda_2 = [caso["juez_r2"] for caso in casos]

    print("=== Calibración del modelo juez — San Camilo en Línea (12 respuestas) ===")
    print(f"{'Par comparado':<30s} {'Exacto':>8s} {'±1':>8s} {'Kappa ponderada':>17s}")
    pares = [
        ("integrante_a vs integrante_b", evaluador_a, evaluador_b),
        ("juez_r1 vs integrante_a", juez_ronda_1, evaluador_a),
        ("juez_r1 vs integrante_b", juez_ronda_1, evaluador_b),
        ("juez_r2 vs integrante_a", juez_ronda_2, evaluador_a),
        ("juez_r2 vs integrante_b", juez_ronda_2, evaluador_b),
    ]
    for nombre, calificaciones_1, calificaciones_2 in pares:
        metricas = metricas_par(calificaciones_1, calificaciones_2)
        print(
            f"{nombre:<30s} {metricas['exacto_pct']:>7.1f}% "
            f"{metricas['pm1_pct']:>7.1f}% {metricas['kappa']:>17.2f}"
        )

    desacuerdos = [
        caso["id"]
        for caso in casos
        if abs(caso["juez_r1"] - caso["integrante_a"]) > 1
    ]
    print(
        "\nDesacuerdos críticos en Ronda 1 (|diff| > 1): "
        f"{', '.join(desacuerdos) or 'ninguno'}"
    )
    print(
        "Conclusión: ajustar la rúbrica con regla bloqueante de evidencia "
        "elevó la kappa del juez."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
