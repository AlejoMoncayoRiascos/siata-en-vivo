"""Copia de demostración. Aplica los rangos de src/concordancia.py a los porcentajes ya publicados.

No usa los CSV originales. Sirve para los rangos de I2 e I3 (CORTES). Las reglas de
src/nivel.py y los rangos de I1 cambian los conteos y se recalculan en el computador.
"""
from html import escape
import os
from pathlib import Path
import sys

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
os.chdir(RAIZ)
sys.path.insert(0, str(RAIZ))
from src.concordancia import CORTES, estado
from src.tablero import generar

for clave, (verde, ambar) in CORTES.items():
    if not 100 >= verde > ambar >= 0:
        raise SystemExit(f"{clave}: el primer número debe ser mayor que el segundo, ambos entre 0 y 100")

ruta = Path("resultados/indicadores.csv")
tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
cambios = []
for clave in CORTES:
    k = clave.lower()
    nuevos = [estado(float(x) if x else None, clave) for x in tabla[k]]
    for i, (antes, ahora) in enumerate(zip(tabla["estado_" + k], nuevos)):
        if antes != ahora:
            f = tabla.loc[i]
            cambios.append(f"| {f.estacion} | {f.variable} | {f.periodo} | {clave} | {float(f[k]):.3f} % | {antes} | {ahora} |")
    tabla["estado_" + k] = nuevos
tabla.to_csv(ruta, index=False, lineterminator="\n")
generar()

rangos = " · ".join(f"{k}: aceptable desde {a} %, crítico por debajo de {b} %" for k, (a, b) in CORTES.items())
version = os.environ.get("GITHUB_SHA", "local")[:7]
aviso = ('<div style="background:#ffc52e;color:#12262e;padding:10px 24px;font:700 15px/1.4 Arial,sans-serif;text-align:center">'
         f"Copia de demostración · cambio {escape(version)} · {escape(rangos)}</div>")
html = Path("tablero/salud.html").read_text(encoding="utf8")
assert html.count("<header") == 1
sitio = Path("_site/tablero")
sitio.mkdir(parents=True, exist_ok=True)
(sitio / "salud.html").write_text(html.replace("<header", aviso + "<header", 1), encoding="utf8", newline="\n")
Path("_site/index.html").write_text('<!doctype html><meta charset="utf-8"><title>Demostración SIATA</title>'
                                    '<meta http-equiv="refresh" content="0;url=tablero/salud.html">', encoding="utf8")

resumen = [f"### {rangos}", ""]
resumen += (["| Estación | Variable | Periodo | Indicador | Valor | Antes | Ahora |", "|---|---|---|---|---|---|---|", *cambios]
            if cambios else ["Ningún estado cambió frente a la entrega oficial."])
print("\n".join(resumen))
if "GITHUB_STEP_SUMMARY" in os.environ:
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as f:
        f.write("\n".join(resumen) + "\n")
