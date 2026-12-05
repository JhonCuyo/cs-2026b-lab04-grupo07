import pytest

from evaluacion.evals.juez.concordancia import kappa_ponderada, main, metricas_par


def test_kappa_ponderada_es_uno_para_acuerdo_perfecto():
    assert kappa_ponderada([1, 2, 4, 5], [1, 2, 4, 5]) == 1.0


def test_kappa_ponderada_es_uno_para_acuerdo_constante():
    assert kappa_ponderada([5, 5], [5, 5]) == 1.0


def test_metricas_par_calcula_acuerdo_exacto_pm1_y_kappa():
    assert metricas_par([1, 2, 3], [1, 3, 4]) == {
        "exacto_pct": 33.3,
        "pm1_pct": 100.0,
        "kappa": 0.75,
    }


@pytest.mark.parametrize(
    ("y1", "y2", "categorias"),
    [
        ([], [], (1, 2, 3, 4, 5)),
        ([1], [], (1, 2, 3, 4, 5)),
        ([0], [1], (1, 2, 3, 4, 5)),
        ([1], [1], (1,)),
        ([1], [1], (1, 1)),
    ],
)
def test_kappa_ponderada_rechaza_entradas_invalidas(y1, y2, categorias):
    with pytest.raises(ValueError):
        kappa_ponderada(y1, y2, categorias)


def test_main_imprime_concordancia_y_desacuerdo_critico(capsys):
    assert main() == 0

    salida = capsys.readouterr().out
    assert "juez_r2 vs integrante_a" in salida
    assert "v1-F6" in salida
