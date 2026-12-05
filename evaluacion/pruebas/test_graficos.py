import pytest

from evaluacion.reportes import generar_graficos


@pytest.mark.parametrize(
    "generador,nombre_archivo",
    [
        (generar_graficos.generar_antes_despues, "antes_despues.png"),
        (generar_graficos.generar_juez, "juez_calibracion.png"),
    ],
)
def test_generadores_crean_imagenes_png(
    generador, nombre_archivo, tmp_path, monkeypatch
):
    reportes_fuente = generar_graficos.DIR_REPORTES
    for archivo in ("eval_v1.json", "eval_v2.json", "eval_v2_post_e6.json"):
        origen = reportes_fuente / archivo
        if origen.is_file():
            (tmp_path / archivo).write_bytes(origen.read_bytes())

    monkeypatch.setattr(generar_graficos, "DIR_REPORTES", tmp_path)
    monkeypatch.setattr(
        generar_graficos,
        "DIR_JUEZ",
        generar_graficos.pathlib.Path(__file__).resolve().parents[1]
        / "evals"
        / "juez",
    )

    generador()

    imagen = (tmp_path / nombre_archivo).read_bytes()
    assert imagen.startswith(b"\x89PNG\r\n\x1a\n")
