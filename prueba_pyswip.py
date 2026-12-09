# Prueba de que Python se conecta con SWI-Prolog (ejemplo de la consigna).
# Correr con:  python prueba_pyswip.py
from pyswip import Prolog

prolog = Prolog()
prolog.assertz("father(michael,john)")
prolog.assertz("father(michael,gina)")
print(list(prolog.query("father(michael,X)")))
# Tiene que mostrar: [{'X': 'john'}, {'X': 'gina'}]
