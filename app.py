# PizzaBot - servidor web
# Conecta la página con la base de conocimiento en Prolog usando PySwip.
#
# Para correrlo:   python app.py
# Después abrir:   http://127.0.0.1:5000

import time
from typing import Any

from flask import Flask, jsonify, render_template, request
from pyswip import Prolog

app = Flask(__name__)
prolog = Prolog()
prolog.consult("pizzeria.pl")


def texto(x) -> Any:
    # PySwip a veces devuelve bytes; lo pasamos a texto normal
    if isinstance(x, bytes):
        return x.decode("utf-8")
    if isinstance(x, list):
        return [texto(e) for e in x]
    return x if isinstance(x, (int, float)) else str(x)


def consultar(q) -> list[dict[str, Any]]:
    return [{k: texto(v) for k, v in r.items()} for r in prolog.query(q)]


def atomo(s):
    # Pone el texto entre comillas simples para que Prolog lo tome como átomo
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"


def nombre(id_pizzeria):
    if id_pizzeria == "obelisco":
        return "Obelisco (salida)"
    return consultar(f"pizzeria({id_pizzeria}, N, _, _, _)")[0]["N"]


@app.route("/")
def inicio():
    return render_template("index.html")


# ---------- 1. Sistema experto ----------

@app.route("/preguntas")
def preguntas():
    return jsonify(consultar("pregunta(Id, Texto, Opciones)"))


@app.route("/recomendar", methods=["POST"])
def recomendar():
    respuestas = request.json
    validas = {p["Id"]: p["Opciones"] for p in consultar("pregunta(Id, _, Opciones)")}
    list(prolog.query("limpiar"))
    for pregunta, valor in respuestas.items():
        if pregunta in validas and valor in validas[pregunta]:
            list(prolog.query(f"responder({pregunta}, {valor})"))

    # Las tres mejores, más las que empaten con la tercera
    ranking = consultar("recomendar(R), member(Total-P, R)")
    ranking = [r for r in ranking if r["Total"] >= ranking[:3][-1]["Total"]]

    resultado = []
    for r in ranking:
        datos = consultar(f"pizzeria({r['P']}, Nombre, Dir, _, _), puntaje({r['P']}, _, Motivos)")[0]
        resultado.append({"nombre": datos["Nombre"], "direccion": datos["Dir"],
                          "puntos": r["Total"], "motivos": datos["Motivos"]})
    return jsonify(resultado)


# ---------- 2 y 3. Pedido: autómata + máquina de Turing ----------

@app.route("/pedido", methods=["POST"])
def pedido():
    txt = request.json.get("texto", "")[:100]
    r = consultar(f"revisar_pedido({atomo(txt)}, Palabras, Camino, Resultado)")[0]
    respuesta = {"palabras": r["Palabras"], "camino": r["Camino"],
                 "valido": r["Resultado"] == "valido"}
    if respuesta["valido"]:
        palabras = "[" + ",".join(atomo(p) for p in r["Palabras"]) + "]"
        m = consultar(f"cantidades({palabras}, Q), cinta(Q, Cinta), sumar(Cinta, Res, Fotos)")[0]
        respuesta.update({"cinta": m["Cinta"], "resultado": m["Res"],
                          "total": len(m["Res"]), "fotos": m["Fotos"]})
    return jsonify(respuesta)


# ---------- 4. Problema del viajante ----------

@app.route("/ruta", methods=["POST"])
def ruta():
    todas = [r["P"] for r in consultar("pizzeria(P, _, _, _, _)")]
    elegidas = [p for p in request.json if p in todas]
    if not elegidas:
        return jsonify({"error": "Elegí al menos una pizzería"}), 400
    lista = "[" + ",".join(elegidas) + "]"

    t = time.perf_counter()
    exacta = consultar(f"ruta_exacta({lista}, Ruta, Km)")[0]
    t_exacta = (time.perf_counter() - t) * 1000

    t = time.perf_counter()
    rapida = consultar(f"ruta_rapida({lista}, Ruta, Km)")[0]
    t_rapida = (time.perf_counter() - t) * 1000

    # Coordenadas para dibujar el mapa
    lugares = {r["P"]: {"nombre": nombre(r["P"]), "lat": r["Lat"], "lon": r["Lon"]}
               for r in consultar("lugar(P, Lat, Lon)") if r["P"] in exacta["Ruta"]}

    return jsonify({
        "n": len(elegidas),
        "lugares": lugares,
        "exacta": {"ids": exacta["Ruta"], "ruta": [nombre(p) for p in exacta["Ruta"]], "km": round(exacta["Km"], 1),
                   "ms": round(t_exacta, 1)},
        "rapida": {"ids": rapida["Ruta"], "ruta": [nombre(p) for p in rapida["Ruta"]], "km": round(rapida["Km"], 1),
                   "ms": round(t_rapida, 1)},
    })


@app.route("/pizzerias")
def pizzerias():
    return jsonify(consultar("pizzeria(Id, Nombre, Dir, Zona, _)"))


if __name__ == "__main__":
    app.run(debug=False, threaded=False)
