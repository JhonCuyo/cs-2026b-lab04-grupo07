"""Criterios de aceptación de HU-12 sobre la versión seleccionada por MODULO."""

import csv
import importlib
import io
import os

import pytest

MOD = importlib.import_module(os.environ.get("MODULO", "src.sancamilo.reportes.exportar_ventas"))


def _filas(texto: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(texto.removeprefix("\ufeff")), delimiter=";"))


def _ventas_demo():
    venta = MOD.VentaPuesto
    return [
        venta("A-01", "Especias", 1, "2.675", "EN_PREPARACION"),
        venta("A-01", "Rocoto", 1, "5.50", "PAGADO"),
        venta("A-01", "Cebolla", 3, "3.20", "ENTREGADO"),
        venta(" a-01 ", "Rocoto", 1, "5.50", " pagado "),
        venta("A-01", "Palta", 5, "9.00", "CANCELADO"),
        venta("A-01", "Papa", 4, "4.50", "BORRADOR"),
        venta("A-01", "Maíz", 5, "2.00", "CONFIRMADO"),
        venta("B-05", "Queso", 2, "8.00", "PAGADO"),
    ]


def test_cabecera_bom_agrupacion_orden_y_total():
    texto = MOD.exportar_ventas_puesto_csv(_ventas_demo(), " a-01 ")
    assert texto.startswith("\ufeffproducto;cantidad;total_soles")
    assert _filas(texto)[1:] == [
        ["Rocoto", "2", "11.00"],
        ["Cebolla", "3", "9.60"],
        ["Especias", "1", "2.68"],
        ["TOTAL", "6", "23.28"],
    ]


def test_excluye_otros_puestos_y_estados_no_vendidos():
    filas = _filas(MOD.exportar_ventas_puesto_csv(_ventas_demo(), "A-01"))
    assert [fila[0] for fila in filas[1:]] == ["Rocoto", "Cebolla", "Especias", "TOTAL"]


@pytest.mark.parametrize("nombre", ["=1+1", "+51 999", "-1+1", "  @SUMA(A1)", "\t =1"])
def test_neutraliza_prefijos_de_formula(nombre):
    ventas = [MOD.VentaPuesto("A-01", nombre, 1, "10.00", "PAGADO")]
    filas = _filas(MOD.exportar_ventas_puesto_csv(ventas, "A-01"))
    assert filas[1][0] == "'" + nombre


def test_nombre_con_separador_comillas_y_retorno_de_carro():
    nombre = 'Ají; "especial"\rrojo'
    ventas = [MOD.VentaPuesto("A-01", nombre, 1, "10.00", "PAGADO")]
    filas = _filas(MOD.exportar_ventas_puesto_csv(ventas, "A-01"))
    assert filas[1:] == [[nombre, "1", "10.00"], ["TOTAL", "1", "10.00"]]


def test_total_suma_importes_mostrados_por_producto():
    ventas = [
        MOD.VentaPuesto("A-01", producto, 1, "1.005", "PAGADO")
        for producto in ("A", "B")
    ]
    filas = _filas(MOD.exportar_ventas_puesto_csv(ventas, "A-01"))
    assert filas[1:] == [["A", "1", "1.01"], ["B", "1", "1.01"], ["TOTAL", "2", "2.02"]]


@pytest.mark.parametrize("puesto", ["", "   "])
def test_puesto_vacio_lanza_value_error(puesto):
    with pytest.raises(ValueError, match="puesto"):
        MOD.exportar_ventas_puesto_csv(_ventas_demo(), puesto)


def test_puesto_sin_ventas_validas():
    filas = _filas(MOD.exportar_ventas_puesto_csv(_ventas_demo(), "B-99"))
    assert filas == [["producto", "cantidad", "total_soles"], ["TOTAL", "0", "0.00"]]
