# PizzaBot — cómo correrlo paso a paso

Sistema experto sobre pizzerías porteñas. Trabajo final de Algoritmia y Lógica Computacional (UCA).

**Integrantes:** Milagros Luz Soler y Pablo Lamela · **Docente:** Antonio Quintero Rincón

La primera vez lleva unos 15 minutos. Seguí los pasos en orden.

## Qué hay en la carpeta

| Archivo | Qué es |
|---|---|
| `pizzeria.pl` | El "cerebro" en Prolog: pizzerías, reglas, autómata, máquina de Turing y ruta |
| `app.py` | El servidor en Python que une la página con Prolog |
| `templates/index.html` | La página web |
| `prueba_pyswip.py` | Prueba de que Python se conecta con Prolog |
| `grafico.py` | Mide los tiempos de la ruta y arma `complejidad.png` |
| `analisis_np.py` | Analiza el problema del viajante: en qué casos falla la heurística, gráfico del peor caso (`rutas_ejemplo.png`) y proyección de tiempos |
| `pruebas.py` | 18 casos de prueba de todas las partes del sistema |
| `requirements.txt` | Las librerías de Python que hacen falta |
| `docs/` | El informe (Word) y la guía para el oral (PDF) |

---

## Paso 1 — Instalar Python

1. Entrá a https://www.python.org/downloads/ y bajá la última versión.
2. **Windows:** en el instalador, **tildá "Add python.exe to PATH"** (abajo de todo) antes de darle a Install.
3. Para verificar, abrí una terminal (en Windows buscá "cmd"; en Mac, "Terminal") y escribí:
   ```
   python --version
   ```
   Tiene que decir `Python 3.algo`. En Mac, si no anda, usá `python3` (y `pip3` en vez de `pip`) en todos los pasos.
4. **Linux:** casi siempre ya viene instalado. Verificá con `python3 --version`; si no está, instalalo con el gestor de paquetes (`sudo apt install python3 python3-venv` en Ubuntu/Debian, `sudo pacman -S python` en Arch).

## Paso 2 — Instalar SWI-Prolog

1. Entrá a https://www.swi-prolog.org/download/stable
2. **Windows:** bajá la versión de 64 bits. Cuando el instalador pregunte, elegí **"Add swipl to the system PATH"**.
   **Mac:** con Homebrew: `brew install swi-prolog`
   **Linux:** con el gestor de paquetes: `sudo apt install swi-prolog` (Ubuntu/Debian), `sudo pacman -S swi-prolog` (Arch), `sudo dnf install pl` (Fedora).
3. **Cerrá la terminal y abrila de nuevo.** Verificá con:
   ```
   swipl --version
   ```

## Paso 3 — Abrir la terminal en la carpeta del proyecto

- **Windows:** abrí la carpeta del proyecto en el Explorador, escribí `cmd` en la barra de direcciones (arriba) y apretá Enter.
- **Mac:** clic derecho en la carpeta → "Nuevo terminal en la carpeta".
- **Linux:** abrí una terminal y entrá a la carpeta con `cd`, por ejemplo `cd ~/Projects/pizzabot`.

## Paso 4 — Instalar las librerías

```
pip install -r requirements.txt
```
Si `pip` no se reconoce: `python -m pip install -r requirements.txt`

**Linux:** la mayoría de las distribuciones no deja instalar librerías con `pip` en el Python del sistema (error `externally-managed-environment`). Hay que crear un entorno virtual (venv) dentro de la carpeta del proyecto:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Si usás la terminal fish, el segundo comando es `source .venv/bin/activate.fish`. Cada vez que abras una terminal nueva tenés que volver a activarlo con `source` antes de los pasos 5 y 6. Para saber si está activo: `which python` tiene que mostrar una ruta que termine en `.venv/bin/python`. En VS Code, elegí ese intérprete con "Python: Select Interpreter" y las terminales nuevas lo activan solas.

## Paso 5 — Probar la conexión con Prolog

```
python prueba_pyswip.py
```
Tiene que mostrar:
```
[{'X': 'john'}, {'X': 'gina'}]
```

## Paso 6 — Abrir PizzaBot

```
python app.py
```
Esperá a que aparezca `Running on http://127.0.0.1:5000` y abrí esa dirección en el navegador:

**http://127.0.0.1:5000**

Para apagarlo: en la terminal, `Ctrl + C`.

En la página hay tres partes:
1. **¿A qué pizzería voy?** — el chat del sistema experto. Respondés con botones y te recomienda pizzerías con el porqué.
2. **Hacer un pedido** — armás el pedido con los botones + y − de cada producto. La comanda del costado se va llenando sola y muestra el texto que lee el autómata (por ejemplo `2 muzza, 1 faina, 3 fugazzeta`). Al tocar "Revisar pedido", el autómata revisa que esté bien escrito y la máquina de Turing suma las porciones. Los dos se pueden seguir paso a paso con los botones "Anterior" y "Siguiente" o con la barra. En "Escribir el pedido a mano" se puede probar un pedido mal escrito, como `2 muzza,, faina`, para ver cómo lo rechaza el autómata.
3. **Noche de pizza** — elegís pizzerías y calcula la ruta más corta de dos formas (fuerza bruta y vecino más cercano) para comparar. Las dos rutas se ven en un mapa, con el centro ampliado.

## (Opcional) Pruebas, gráficos y análisis

```
python pruebas.py        # corre los 18 casos de prueba (tiene que decir 18 de 18)
python grafico.py        # mide tiempos y arma complejidad.png
python analisis_np.py    # casos donde falla la heurística + proyección (tarda unos segundos)
```

## (Opcional) Usar Prolog solo

```
swipl pizzeria.pl
```
Y probá, por ejemplo:
```prolog
?- revisar_pedido('2 muzza, 1 faina', Palabras, Camino, R).
?- sumar('11+1+111', Resultado, Fotos).
?- responder(pizza, fugazzeta), recomendar(R).
```
Para salir: `halt.`

---

## Si algo falla

| Problema | Solución |
|---|---|
| `python` no se reconoce | Reinstalá Python tildando "Add python.exe to PATH". En Mac usá `python3`. |
| `swipl` no se reconoce | Reinstalá SWI-Prolog con la opción del PATH y abrí una terminal nueva. |
| `No module named 'pyswip'` o `'flask'` | Te salteaste el Paso 4. En Linux, puede ser que no esté activado el venv (`source .venv/bin/activate`). |
| `externally-managed-environment` al hacer `pip install` (Linux) | Creá y activá el venv como dice el Paso 4. |
| Error que menciona `libswipl` o "SWI-Prolog not found" | Python no encuentra Prolog. Fijate que `swipl --version` ande en esa misma terminal. En Windows, Python y SWI-Prolog tienen que ser los dos de 64 bits. |
| `Address already in use` | Ya está abierto en otra terminal. Cerrala o reiniciá la compu. En Linux también podés liberar el puerto con `fuser -k 5000/tcp`. |
| La página dice que no se puede conectar | Fijate que `python app.py` siga corriendo en la terminal. |

**Consejo:** el día antes del oral, hacé los pasos 5 y 6 en la misma compu que van a llevar.
