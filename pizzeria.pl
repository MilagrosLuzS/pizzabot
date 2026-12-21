:- encoding(utf8).
% =========================================================
%  PizzaBot - Base de conocimiento en Prolog
%  Trabajo final - Algoritmia y Lógica Computacional (UCA)
%
%  1. Sistema experto: recomienda pizzerías porteñas
%  2. Autómata finito: revisa que el pedido esté bien escrito
%  3. Máquina de Turing: suma las porciones del pedido
%  4. Problema del viajante: ruta de una "noche de pizza"
% =========================================================

:- dynamic quiere/2.


% ---------------------------------------------------------
% HECHOS: las pizzerías
% ---------------------------------------------------------
% pizzeria(Id, Nombre, Direccion, Zona, AnioFundacion)
% (0 = no tenemos el dato del año)

pizzeria(guerrin,    'Güerrín',               'Av. Corrientes 1368',        centro,  1932).
pizzeria(cuartetas,  'Las Cuartetas',         'Av. Corrientes 838',         centro,  1932).
pizzeria(palacio,    'El Palacio de la Pizza','Av. Corrientes 751',         centro,  0).
pizzeria(cuartito,   'El Cuartito',           'Talcahuano 937',             centro,  1934).
pizzeria(banchero,   'Banchero',              'Almirante Brown y Suárez',   la_boca, 1932).
pizzeria(inmortales, 'Los Inmortales',        'Av. Corrientes 1369',        centro,  0).
pizzeria(angelin,    'Angelín',               'Av. Córdoba 5270',           palermo, 1938).
pizzeria(kentucky,   'Kentucky',              'Av. Santa Fe y Godoy Cruz',  palermo, 1942).

% especialidad(Pizzeria, Pizza): por qué pizza es famosa
especialidad(guerrin,   muzza).
especialidad(guerrin,   fugazzeta).
especialidad(cuartetas, muzza).
especialidad(cuartetas, jamon_morrones).
especialidad(palacio,   muzza).
especialidad(cuartito,  muzza).
especialidad(cuartito,  fugazzeta).
especialidad(banchero,  fugazzeta).
especialidad(inmortales, muzza).
especialidad(kentucky,  muzza).
especialidad(kentucky,  fugazzeta).
especialidad(angelin,   canchera).
especialidad(angelin,   jamon_morrones).

% Tiene barra para comer de parado
barra(guerrin).
barra(cuartetas).
barra(cuartito).
barra(banchero).
barra(kentucky).

% Acompañamientos que se destacan
acompania(guerrin,   faina).
acompania(cuartetas, faina).
acompania(cuartito,  faina).
acompania(banchero,  faina).
acompania(palacio,   faina).
acompania(kentucky,  empanadas).

% Para mostrar lindo los nombres de las pizzas
nombre_pizza(muzza,          'muzzarella').
nombre_pizza(fugazzeta,      'fugazzeta').
nombre_pizza(jamon_morrones, 'pizza de jamón y morrones').
nombre_pizza(canchera,       'pizza canchera (sin queso)').

nombre_extra(faina,     'se destaca su fainá').
nombre_extra(empanadas, 'se destacan sus empanadas').


% ---------------------------------------------------------
% 1. SISTEMA EXPERTO
% ---------------------------------------------------------
% Las respuestas del usuario se guardan como hechos:
%   quiere(pizza, fugazzeta), quiere(zona, centro), etc.

pregunta(pizza,   '¿Qué pizza tenés ganas de comer?',
         [muzza, fugazzeta, jamon_morrones, canchera, cualquiera]).
pregunta(zona,    '¿Por qué zona andás?',
         [centro, la_boca, palermo, cualquiera]).
pregunta(parado,  '¿Querés comer de parado en la barra, como un clásico porteño?',
         [si, no]).
pregunta(extra,   '¿Con qué la querés acompañar?',
         [faina, empanadas, nada]).
pregunta(historia,'¿Querés que sea una pizzería histórica (antes de 1940)?',
         [si, no]).

% Cada regla suma puntos y deja escrito el motivo.
% punto(Pizzeria, Puntos, Motivo)
punto(P, 3, Motivo) :-
    quiere(pizza, Pizza), Pizza \== cualquiera,
    especialidad(P, Pizza),
    nombre_pizza(Pizza, N),
    format(atom(Motivo), 'es famosa por su ~w', [N]).
punto(P, 2, 'queda en la zona que elegiste') :-
    quiere(zona, Zona), Zona \== cualquiera,
    pizzeria(P, _, _, Zona, _).
punto(P, 2, 'tiene barra para comer de parado') :-
    quiere(parado, si),
    barra(P).
punto(P, 1, Motivo) :-
    quiere(extra, Extra), Extra \== nada,
    acompania(P, Extra),
    nombre_extra(Extra, Motivo).
punto(P, 1, Motivo) :-
    quiere(historia, si),
    pizzeria(P, _, _, _, Anio), Anio > 0, Anio < 1940,
    format(atom(Motivo), 'es histórica: abrió en ~w', [Anio]).

% Puntaje total de una pizzería = suma de las reglas que se cumplen.
puntaje(P, Total, Motivos) :-
    pizzeria(P, _, _, _, _),
    findall(Pts-M, punto(P, Pts, M), Lista),
    pairs_keys_values(Lista, Puntos, Motivos),
    sum_list(Puntos, Total).

% Las pizzerías con puntaje mayor a 0, de mayor a menor.
recomendar(Ranking) :-
    findall(Total-P, (puntaje(P, Total, _), Total > 0), L),
    sort(0, @>=, L, Ranking).

responder(Pregunta, Valor) :-
    retractall(quiere(Pregunta, _)),
    assertz(quiere(Pregunta, Valor)).

limpiar :- retractall(quiere(_, _)).


% ---------------------------------------------------------
% 2. AUTÓMATA FINITO: revisar el pedido
% ---------------------------------------------------------
% Un pedido válido es:  2 muzza, 1 faina, 3 fugazzeta
% Primero se separa el texto en "tokens" (palabras):
%   num   -> un número (2, 10, ...)
%   prod  -> un producto de la carta
%   coma  -> una coma
% Después el autómata lee los tokens de a uno:
%
%   q0 --num--> q1 --prod--> q2 (FINAL) --coma--> q0
%
% Si un token no tiene flecha, se va al estado 'error'.

producto(muzza).
producto(fugazzeta).
producto(jamon_morrones).
producto(napolitana).
producto(calabresa).
producto(canchera).
producto(faina).
producto('fainá').
producto(empanada).
producto(empanadas).

inicial(q0).
final(q2).
flecha(q0, num,  q1).
flecha(q1, prod, q2).
flecha(q2, coma, q0).

% Separar el texto en palabras (la coma queda como palabra aparte).
tokens(Texto, Palabras) :-
    downcase_atom(Texto, T),
    atomic_list_concat(Partes, ',', T),
    atomic_list_concat(Partes, ' , ', T2),
    split_string(T2, " ", " ", L),
    exclude(==(""), L, L2),
    maplist([S, A]>>atom_string(A, S), L2, Palabras).

% Qué tipo de token es cada palabra.
tipo(',', coma) :- !.
tipo(P, num)    :- atom_number(P, N), integer(N), N > 0, !.
tipo(P, prod)   :- producto(P), !.
tipo(_, desconocido).

% recorrer(+Estado, +Tipos, -Camino)
recorrer(E, [], [E]).
recorrer(E, [T|Ts], [E|Camino]) :-
    (   flecha(E, T, E2) -> true ; E2 = error ),
    recorrer(E2, Ts, Camino).

% revisar_pedido(+Texto, -Palabras, -Camino, -Resultado)
revisar_pedido(Texto, Palabras, Camino, Resultado) :-
    tokens(Texto, Palabras),
    maplist(tipo, Palabras, Tipos),
    inicial(Q0),
    recorrer(Q0, Tipos, Camino),
    last(Camino, Ultimo),
    (   final(Ultimo) -> Resultado = valido ; Resultado = invalido ).


% ---------------------------------------------------------
% 3. MÁQUINA DE TURING: sumar las porciones
% ---------------------------------------------------------
% Las cantidades se escriben con palitos: 2 + 1 + 3 = 11+1+111
% La máquina deja 111111 (6 porciones).
% Idea: cambia un '+' por '1', va al final, borra un '1' y vuelve.
% Repite hasta que no quedan '+'.
%
% mt(Estado, Lee, Escribe, Movimiento, NuevoEstado)   '_' = blanco

mt(q0, '1', '1', der, q0).    % avanza buscando un +
mt(q0, '+', '1', der, q1).    % encontró un +: lo cambia por 1
mt(q0, '_', '_', izq, fin).   % no hay más +: terminó
mt(q1, '1', '1', der, q1).    % va hasta el final
mt(q1, '+', '+', der, q1).
mt(q1, '_', '_', izq, q2).
mt(q2, '1', '_', izq, q3).    % borra el último 1
mt(q3, '1', '1', izq, q3).    % vuelve al principio
mt(q3, '+', '+', izq, q3).
mt(q3, '_', '_', der, q0).

% La cinta se guarda en tres partes: Izquierda (al revés), Actual, Derecha.
mover(der, Izq, Act, [],     [Act|Izq], '_', []).
mover(der, Izq, Act, [D|Ds], [Act|Izq], D,   Ds).
mover(izq, [],     Act, Der, [], '_', [Act|Der]).
mover(izq, [I|Is], Act, Der, Is, I,   [Act|Der]).

% sumar(+Cinta, -Resultado, -Fotos)
sumar(Cinta, Resultado, Fotos) :-
    atom_chars(Cinta, [Primero|Resto]),
    paso(q0, [], Primero, Resto, Fotos, IzqF, ActF, DerF),
    reverse(IzqF, I),
    append(I, [ActF|DerF], Final),
    exclude(==('_'), Final, Limpia),
    atomic_list_concat(Limpia, '', Resultado).

paso(fin, Izq, Act, Der, [Foto], Izq, Act, Der) :- !,
    foto(fin, Izq, Act, Der, Foto).
paso(Estado, Izq, Act, Der, [Foto|Fotos], IF, AF, DF) :-
    foto(Estado, Izq, Act, Der, Foto),
    mt(Estado, Act, Escribe, Mov, Nuevo),
    mover(Mov, Izq, Escribe, Der, Izq2, Act2, Der2),
    paso(Nuevo, Izq2, Act2, Der2, Fotos, IF, AF, DF).

% "Foto" de la cinta: el estado va entre corchetes donde está el cabezal.
foto(Estado, Izq, Act, Der, Texto) :-
    reverse(Izq, I),
    atomic_list_concat(I, '', A),
    atomic_list_concat(Der, '', B),
    format(atom(Texto), '~w[~w]~w~w', [A, Estado, Act, B]).

% Arma la cinta a partir del pedido: [2,1,3] -> '11+1+111'
cinta(Cantidades, Cinta) :-
    maplist([N, Palitos]>>(length(L, N), maplist(=('1'), L),
                           atomic_list_concat(L, '', Palitos)),
            Cantidades, Grupos),
    atomic_list_concat(Grupos, '+', Cinta).

% Toma las cantidades de las palabras del pedido.
cantidades(Palabras, Cantidades) :-
    include([P]>>tipo(P, num), Palabras, Nums),
    maplist(atom_number, Nums, Cantidades).


% ---------------------------------------------------------
% 4. PROBLEMA DEL VIAJANTE: noche de pizza
% ---------------------------------------------------------
% Coordenadas aproximadas (latitud, longitud).
lugar(obelisco,  -34.6037, -58.3816).
lugar(guerrin,   -34.6040, -58.3866).
lugar(cuartetas, -34.6036, -58.3789).
lugar(palacio,   -34.6035, -58.3776).
lugar(cuartito,  -34.5988, -58.3851).
lugar(banchero,  -34.6344, -58.3631).
lugar(inmortales, -34.6041, -58.3864).
lugar(angelin,   -34.5915, -58.4357).
lugar(kentucky,  -34.5796, -58.4263).

% Distancia en km con la fórmula de haversine, x 1,3 porque las calles no son rectas.
distancia(A, B, D) :-
    lugar(A, La1, Lo1),
    lugar(B, La2, Lo2),
    P1 is La1 * pi / 180, P2 is La2 * pi / 180,
    DLa is (La2 - La1) * pi / 180,
    DLo is (Lo2 - Lo1) * pi / 180,
    H is sin(DLa/2)**2 + cos(P1) * cos(P2) * sin(DLo/2)**2,
    D is 2 * 6371 * asin(sqrt(H)) * 1.3.

% Largo total de una ruta.
largo([_], 0).
largo([A, B|Resto], Total) :-
    distancia(A, B, D),
    largo([B|Resto], T),
    Total is D + T.

% FUERZA BRUTA: prueba todos los órdenes posibles. O(n!)
% Sale y vuelve al Obelisco.
ruta_exacta(Pizzerias, Mejor, Km) :-
    findall(K-R,
            ( permutation(Pizzerias, P),
              append([obelisco|P], [obelisco], R),
              largo(R, K) ),
            Todas),
    keysort(Todas, [Km-Mejor|_]).

% VECINO MÁS CERCANO: siempre va a la pizzería más cercana. O(n^2)
ruta_rapida(Pizzerias, Ruta, Km) :-
    vecino(obelisco, Pizzerias, Camino),
    append([obelisco|Camino], [obelisco], Ruta),
    largo(Ruta, Km).

vecino(_, [], []).
vecino(Actual, Pendientes, [Sig|Resto]) :-
    findall(D-P, (member(P, Pendientes), distancia(Actual, P, D)), L),
    keysort(L, [_-Sig|_]),
    select(Sig, Pendientes, Quedan),
    vecino(Sig, Quedan, Resto).
