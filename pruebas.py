# Pruebas de PizzaBot: cada caso tiene una entrada, lo que esperamos y lo que da.
# Correr con:  python pruebas.py
from pyswip import Prolog

prolog = Prolog()
prolog.consult("pizzeria.pl")

casos = []   # (tema, entrada, esperado, obtenido, ¿está bien?)


def uno(q):
    return list(prolog.query(q))[0]


def recomendar(respuestas):
    list(prolog.query("limpiar"))
    for p, v in respuestas.items():
        list(prolog.query(f"responder({p}, {v})"))
    return [str(r["P"]) for r in prolog.query("recomendar(R), member(_-P, R)")]


# ---------- Sistema experto ----------
r = recomendar({"pizza": "fugazzeta", "zona": "centro", "parado": "si", "extra": "faina", "historia": "si"})
casos.append(("Sistema experto", "fugazzeta, centro, parado, fainá, histórica",
              "guerrin o cuartito", r[0], r[0] in ("guerrin", "cuartito")))

r = recomendar({"pizza": "canchera", "zona": "cualquiera", "parado": "no", "extra": "nada", "historia": "no"})
casos.append(("Sistema experto", "pizza canchera", "angelin", r[0], r[0] == "angelin"))

r = recomendar({"pizza": "muzza", "zona": "palermo", "parado": "si", "extra": "empanadas", "historia": "no"})
casos.append(("Sistema experto", "muzza, Palermo, parado, empanadas", "kentucky", r[0], r[0] == "kentucky"))

r = recomendar({"pizza": "cualquiera", "zona": "cualquiera", "parado": "no", "extra": "nada", "historia": "no"})
casos.append(("Sistema experto", "no pide nada en particular", "ninguna", r[0] if r else "ninguna", r == []))

# ---------- Autómata ----------
for pedido, esperado in [("2 muzza, 1 faina, 3 fugazzeta", "valido"), ("1 canchera", "valido"), ("1 jamon_morrones", "valido"),
                         ("2 muzza,, faina", "invalido"), ("dos muzza", "invalido"),
                         ("2 muzza 1 faina", "invalido"), ("2", "invalido"), ("3 sushi", "invalido")]:
    res = str(uno(f"revisar_pedido('{pedido}', _, _, R)")["R"])
    casos.append(("Autómata", pedido, esperado, res, res == esperado))

# ---------- Máquina de Turing ----------
for cinta, esperado in [("1", "1"), ("1+1", "11"), ("11+1+111", "111111"), ("111+11", "11111")]:
    res = str(uno(f"sumar('{cinta}', S, _)")["S"])
    casos.append(("Máquina de Turing", cinta, esperado, res, res == esperado))

# ---------- Viajante ----------
todas = "[guerrin,cuartetas,palacio,cuartito,banchero,inmortales,angelin,kentucky]"
e = uno(f"ruta_exacta({todas}, _, K)")["K"]
v = uno(f"ruta_rapida({todas}, _, K)")["K"]
casos.append(("Viajante", "las 8: exacta vs. rápida", "exacta <= rápida",
              f"{e:.1f} km vs. {v:.1f} km", e <= v))

r = " -> ".join(str(x) for x in uno("ruta_exacta([banchero], R, _)")["R"])
casos.append(("Viajante", "una sola pizzería", "obelisco -> banchero -> obelisco", r,
              r == "obelisco -> banchero -> obelisco"))

# ---------- Resultado ----------
for tema, entrada, esperado, obtenido, ok in casos:
    print(f"{'OK ' if ok else 'MAL'} | {tema:17} | {entrada:42} | esperado: {esperado:32} | obtenido: {obtenido}")
print(f"\n{sum(c[4] for c in casos)} de {len(casos)} pruebas correctas")
