# Mide cuánto tarda cada algoritmo de la ruta según la cantidad de pizzerías
# y guarda el gráfico en complejidad.png
# Correr con:  python grafico.py   (necesita matplotlib)
import time
import matplotlib.pyplot as plt
from pyswip import Prolog

prolog = Prolog()
prolog.consult("pizzeria.pl")
todas = [r["P"] for r in prolog.query("pizzeria(P, _, _, _, _)")]


def medir(predicado, n):
    lista = "[" + ",".join(todas[:n]) + "]"
    t = time.perf_counter()
    list(prolog.query(f"{predicado}({lista}, R, K)"))
    return (time.perf_counter() - t) * 1000  # en milisegundos


medir("ruta_exacta", 2)  # la primera consulta siempre tarda un poco más; la descartamos
medir("ruta_rapida", 2)

ns = list(range(1, len(todas) + 1))
exacta = [medir("ruta_exacta", n) for n in ns]
rapida = [medir("ruta_rapida", n) for n in ns]

for n, a, b in zip(ns, exacta, rapida):
    print(f"n={n}: fuerza bruta {a:8.2f} ms   vecino más cercano {b:6.2f} ms")

plt.figure(figsize=(7, 4))
plt.plot(ns, exacta, "o-", color="#b3261e", label="Fuerza bruta  O(n!)")
plt.plot(ns, rapida, "s-", color="#e0a030", label="Vecino más cercano  O(n²)")
plt.yscale("log")
plt.xlabel("Cantidad de pizzerías (n)")
plt.ylabel("Tiempo (ms, escala logarítmica)")
plt.title("Tiempo para calcular la ruta")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("complejidad.png", dpi=150)
print("Gráfico guardado en complejidad.png")
