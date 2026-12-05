"""Borrador didáctico: sumar por nombre y serializar CSV, sin integrar al dominio."""

import csv
import io
from dataclasses import dataclass


@dataclass(frozen=True)
class VentaPuesto:
    puesto: str
    producto: str
    cantidad: int
    precio_unitario: str
    estado: str


def exportar_ventas_puesto_csv(ventas: list[VentaPuesto], puesto: str) -> str:
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, delimiter=";")
    escritor.writerow(("producto", "cantidad", "total_soles"))
    totales: dict[str, tuple[int, float]] = {}
    for venta in ventas:
        if venta.puesto != puesto:
            continue
        cantidad, monto = totales.get(venta.producto, (0, 0.0))
        totales[venta.producto] = (
            cantidad + venta.cantidad,
            monto + venta.cantidad * float(venta.precio_unitario),
        )
    ordenados = sorted(totales.items(), key=lambda item: -item[1][1])
    for producto, (cantidad, monto) in ordenados:
        # La muestra rechaza estos nombres; solo HU-12 sabe exportarlos neutralizados.
        if producto.lstrip().startswith(("=", "+", "-", "@")):
            raise ValueError("Nombre no admitido en el borrador.")
        escritor.writerow((producto, cantidad, f"{monto:.2f}"))

    unidades = sum(cantidad for cantidad, _ in totales.values())
    total = sum(monto for _, monto in totales.values())
    escritor.writerow(("TOTAL", unidades, f"{total:.2f}"))
    return salida.getvalue()
