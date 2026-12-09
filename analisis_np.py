# Análisis del problema del viajante (NP)
# 1. Busca en qué combinaciones de pizzerías la heurística NO da la mejor ruta.
# 2. Dibuja un ejemplo donde la heurística falla (rutas_ejemplo.png).
# 3. Proyecta cuánto tardaría la fuerza bruta con más pizzerías.
#
# Correr con:  python analisis_np.py   (necesita matplotlib)
import itertools
import math
import time
import matplotlib.pyplot as plt
from pyswip import Prolog

prolog = Prolog()
prolog.consult("pizzeria.pl")
todas = [r["P"] for r in prolog.query("pizzeria(P, _, _, _, _)")]


def ruta(predicado, pizzerias):
    lista = "[" + ",".join(pizzerias) + "]"
    r = list(prolog.query(f"{predicado}({lista}, Ruta, Km)"))[0]
    return [str(x) for x in r["Ruta"]], r["Km"]


# ---------- 1. ¿En cuántos casos falla la heurística? ----------
print("1) Combinaciones de pizzerías donde el vecino más cercano NO da la mejor ruta")
total, fallas, peor = 0, 0, (0, None)
desvios = []
for n in range(3, len(todas) + 1):
    total_n, fallas_n = 0, 0
    for grupo in itertools.combinations(todas, n):
        _, km_exacta = ruta("ruta_exacta", grupo)
        _, km_rapida = ruta("ruta_rapida", grupo)
        total_n += 1
        if km_rapida > km_exacta + 0.001:
            fallas_n += 1
            desvio = (km_rapida / km_exacta - 1) * 100
            desvios.append(desvio)
            if desvio > peor[0]:
                peor = (desvio, grupo)
    print(f"   n={n}: {fallas_n} de {total_n} combinaciones")
    total += total_n
    fallas += fallas_n
print(f"   TOTAL: falla en {fallas} de {total} combinaciones "
      f"({fallas / total * 100:.0f} %).")
print(f"   Cuando falla, la ruta es en promedio {sum(desvios) / len(desvios):.1f} % más larga; "
      f"en el peor caso, {peor[0]:.1f} % -> {peor[1]}")


# ---------- 2. Dibujar el peor caso ----------
coords = {str(r["L"]): (r["La"], r["Lo"]) for r in prolog.query("lugar(L, La, Lo)")}
nombres = {str(r["P"]): str(r["N"]) for r in prolog.query("pizzeria(P, N, _, _, _)")}
nombres["obelisco"] = "Obelisco"

grupo = peor[1]
r_exacta, km_e = ruta("ruta_exacta", grupo)
r_rapida, km_r = ruta("ruta_rapida", grupo)

fig, ejes = plt.subplots(1, 2, figsize=(11, 6))
for eje, r, km, titulo, color in [
        (ejes[0], r_exacta, km_e, "Fuerza bruta (la mejor)", "#b3261e"),
        (ejes[1], r_rapida, km_r, "Vecino más cercano", "#e0a030")]:
    xs = [coords[p][1] for p in r]
    ys = [coords[p][0] for p in r]
    eje.plot(xs, ys, "-o", color=color, linewidth=2)
    # En cada punto, solo el número de orden (los nombres van abajo, para que no se pisen)
    for orden, p in enumerate(r[:-1]):
        dx = 8 if orden % 2 else -14
        eje.annotate(str(orden), (coords[p][1], coords[p][0]), xytext=(dx, 6),
                     textcoords="offset points", fontsize=10, fontweight="bold")
    lista = "\n".join(f"{k}. {nombres[p]}" for k, p in enumerate(r[:-1]))
    eje.text(0.02, -0.04, lista, transform=eje.transAxes, fontsize=9, va="top")
    eje.set_title(f"{titulo}: {km:.1f} km")
    eje.set_xticks([])
    eje.set_yticks([])
    eje.margins(0.2)
fig.suptitle(f"La heurística elige un camino {peor[0]:.1f} % más largo (0 = salida en el Obelisco)")
fig.subplots_adjust(bottom=0.27, top=0.88, wspace=0.1)
fig.savefig("rutas_ejemplo.png", dpi=150)
print("\n2) Gráfico del peor caso guardado en rutas_ejemplo.png")
print("   Exacta: ", " -> ".join(nombres[p] for p in r_exacta), f"({km_e:.1f} km)")
print("   Rápida: ", " -> ".join(nombres[p] for p in r_rapida), f"({km_r:.1f} km)")


# ---------- 3. Proyección del tiempo de la fuerza bruta ----------
# Medimos cuánto tarda en evaluar UNA ruta con las 8 pizzerías
# y multiplicamos por la cantidad de rutas (n!) para otros n.
ruta("ruta_exacta", todas[:2])          # la primera consulta tarda más; la descartamos
t = time.perf_counter()
ruta("ruta_exacta", todas)
segundos = time.perf_counter() - t
por_ruta = segundos / math.factorial(len(todas))

print(f"\n3) Proyección (medido con n={len(todas)}: {segundos * 1000:.0f} ms, "
      f"{por_ruta * 1e6:.1f} microsegundos por ruta)")


def lindo(seg):
    if seg < 60:
        return f"{seg:.1f} segundos"
    if seg < 3600:
        return f"{seg / 60:.1f} minutos"
    if seg < 86400:
        return f"{seg / 3600:.1f} horas"
    if seg < 365 * 86400:
        return f"{seg / 86400:.0f} días"
    return f"{seg / (365 * 86400):,.0f} años".replace(",", ".")


for n in [8, 10, 12, 15, 20]:
    print(f"   n={n:2d}: {math.factorial(n):>22,} rutas -> {lindo(math.factorial(n) * por_ruta)}"
          .replace(",", "."))
