"""Ejecutor de las 8 compuertas de calidad sobre un módulo de San Camilo en Línea."""

from __future__ import annotations

import ast
import json
import os
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
PATRON_SECRETOS = re.compile(
    r"(?i)(api[_-]?key|secret|token|password|passwd)\s*=\s*['\"][^'\"]{6,}['\"]|sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}"
)


def _binario(nombre: str) -> str:
    local = pathlib.Path(sys.executable).parent / nombre
    return str(local) if local.exists() else nombre


def _ruta_modulo(modulo: str) -> pathlib.Path:
    rel = pathlib.Path(*modulo.split(".")).with_suffix(".py")
    p = RAIZ / rel
    if not p.exists():
        raise FileNotFoundError(f"No se encontró el módulo {modulo} en {p}")
    return p


def _aprobadas() -> set[str]:
    archivo = RAIZ / "calidad" / "dependencias_aprobadas.txt"
    return {
        ln.strip()
        for ln in archivo.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    }


def compuerta_dependencias(ruta: pathlib.Path) -> tuple[bool, str]:
    aprobadas = _aprobadas()
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    usadas = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                usadas.add(alias.name.split(".")[0])
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            usadas.add(nodo.module.split(".")[0])
    no_aprobadas = sorted(usadas - aprobadas)
    if no_aprobadas:
        return False, f"no aprobadas: {', '.join(no_aprobadas)}"
    return True, f"{len(usadas)} importaciones aprobadas"


def compuerta_pruebas_y_cobertura(modulo: str, ruta_test: str | None) -> tuple[tuple[bool, str], tuple[bool, str]]:
    objetivo = ruta_test or "tests"
    env = os.environ.copy()
    env["MODULO"] = modulo
    cmd = [
        sys.executable, "-m", "pytest", "-q",
        f"--cov={modulo}", "--cov-report=term-missing", objetivo,
    ]
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, env=env, check=False)
    salida = r.stdout + "\n" + r.stderr
    m_pass = re.search(r"(\d+)\s+passed", salida)
    m_fail = re.search(r"(\d+)\s+failed", salida)
    m_err = re.search(r"(\d+)\s+error", salida)
    pasan = int(m_pass.group(1)) if m_pass else 0
    fallan = (int(m_fail.group(1)) if m_fail else 0) + (int(m_err.group(1)) if m_err else 0)
    ok_pruebas = r.returncode == 0 and pasan > 0 and fallan == 0
    msg_pruebas = f"{pasan} pasan, {fallan} fallan"

    m_cov = re.search(r"TOTAL\s+\d+\s+\d+\s+(\d+)%", salida)
    cov = int(m_cov.group(1)) if m_cov else 0
    ok_cov = cov >= 85
    msg_cov = f"{cov} % (mínimo 85 %)"
    return (ok_pruebas, msg_pruebas), (ok_cov, msg_cov)


def compuerta_ruff(ruta: pathlib.Path) -> tuple[bool, str]:
    r = subprocess.run([_binario("ruff"), "check", "--output-format=json", str(ruta)], cwd=RAIZ, capture_output=True, text=True, check=False)
    try:
        hallazgos = json.loads(r.stdout or "[]")
    except json.JSONDecodeError:
        hallazgos = [{"code": "ERR"}] if r.returncode != 0 else []
    return len(hallazgos) == 0, f"{len(hallazgos)} hallazgo(s)"


def compuerta_bandit(ruta: pathlib.Path) -> tuple[bool, str]:
    r = subprocess.run([_binario("bandit"), "-q", "-f", "json", str(ruta)], cwd=RAIZ, capture_output=True, text=True, check=False)
    try:
        datos = json.loads(r.stdout or "{}")
        res = datos.get("results", [])
    except json.JSONDecodeError:
        res = []
    if not res:
        return True, "sin hallazgos"
    detalle = ", ".join(f"{x['test_id']} ({x['issue_severity']})" for x in res)
    return False, detalle


def compuerta_radon(ruta: pathlib.Path) -> tuple[bool, str]:
    r = subprocess.run([_binario("radon"), "cc", "-j", str(ruta)], cwd=RAIZ, capture_output=True, text=True, check=False)
    datos = json.loads(r.stdout or "{}")
    bloques = [b for lista in datos.values() for b in lista]
    if not bloques:
        return True, "máximo A (CC=1)"
    peor = max(bloques, key=lambda b: b["complexity"])
    cc = peor["complexity"]
    grado = peor["rank"]
    return cc <= 10, f"máximo {grado} (CC={cc})"


def compuerta_secretos(ruta: pathlib.Path) -> tuple[bool, str]:
    hallazgos = PATRON_SECRETOS.findall(ruta.read_text(encoding="utf-8"))
    return len(hallazgos) == 0, f"{len(hallazgos)} posible(s) secreto(s)"


def compuerta_arquitectura() -> tuple[bool, str]:
    """Comprueba que lint-imports verificó los contratos del monolito."""
    try:
        proceso = subprocess.run(
            [_binario("lint-imports")],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as error:
        return False, f"no se pudo ejecutar lint-imports: {error}"

    resumen = re.search(
        r"Contracts:\s*(\d+)\s+kept,\s*(\d+)\s+broken",
        proceso.stdout + "\n" + proceso.stderr,
    )
    if resumen is None:
        return False, f"lint-imports no emitió un resumen (código {proceso.returncode})"
    mantenidos, rotos = map(int, resumen.groups())
    ok = proceso.returncode == 0 and mantenidos >= 2 and rotos == 0
    return ok, f"{mantenidos} contratos mantenidos, {rotos} rotos"


def main() -> int:
    if len(sys.argv) < 2:
        print("Uso: python calidad/verificar.py <modulo.python> [ruta_pruebas]")
        return 2
    modulo = sys.argv[1]
    ruta_test = sys.argv[2] if len(sys.argv) >= 3 else None
    ruta = _ruta_modulo(modulo)

    print(f"Compuertas de calidad · {modulo}")
    (ok_pruebas, msg_pruebas), (ok_cov, msg_cov) = compuerta_pruebas_y_cobertura(modulo, ruta_test)
    resultados = [
        ("Dependencias aprobadas", *compuerta_dependencias(ruta)),
        ("Pruebas", ok_pruebas, msg_pruebas),
        ("Cobertura", ok_cov, msg_cov),
        ("Ruff (estilo y errores)", *compuerta_ruff(ruta)),
        ("Bandit (seguridad)", *compuerta_bandit(ruta)),
        ("Radon (complejidad)", *compuerta_radon(ruta)),
        ("Secretos en el código", *compuerta_secretos(ruta)),
        ("Arquitectura (lint-imports)", *compuerta_arquitectura()),
    ]
    aprobadas = sum(1 for _, ok, _ in resultados if ok)
    for nombre, ok, detalle in resultados:
        etiqueta = "[PASA]" if ok else "[FALLA]"
        print(f"  {etiqueta:<7} {nombre:<26} {detalle}")
    print(f"  Resultado: {aprobadas}/{len(resultados)} compuertas aprobadas")
    return 0 if aprobadas == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
