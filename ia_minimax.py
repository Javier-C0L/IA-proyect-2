# -*- coding: utf-8 -*-
"""
ia_minimax.py
=============
Implementacion del algoritmo Minimax con poda Alfa-Beta para la Maquina
(caballo blanco) del juego "Knight Energy", junto con la funcion de
utilidad heuristica que evalua los estados del tablero en los nodos
hoja del arbol de busqueda (cuando se alcanza la profundidad limite,
o cuando el juego termina antes de llegar a esa profundidad).

NIVELES DE DIFICULTAD (segun el enunciado del proyecto):
    Principiante -> profundidad limite = 2
    Amateur      -> profundidad limite = 4
    Experto      -> profundidad limite = 6

"Decisiones imperfectas": en lugar de evaluar el estado terminal exacto
del juego completo (lo cual seria computacionalmente muy costoso, ya que
el juego puede durar muchos movimientos), el arbol se corta en la
profundidad indicada por el nivel y se usa una HEURISTICA para estimar
que tan bueno es ese estado intermedio para la Maquina. Esto es
precisamente lo que se llama "Minimax con decisiones imperfectas":
el algoritmo decide su mejor jugada basandose en una estimacion (no en
la certeza absoluta de cual de los dos jugadores ganara al final).
"""

import math
from game_logic import MAQUINA, HUMANO, TAMANO_TABLERO

# ---------------------------------------------------------------------------
# NIVELES DE DIFICULTAD -> PROFUNDIDAD DEL ARBOL MINIMAX
# ---------------------------------------------------------------------------
PROFUNDIDAD_POR_NIVEL = {
    "PRINCIPIANTE": 2,
    "AMATEUR": 4,
    "EXPERTO": 6,
}

# ---------------------------------------------------------------------------
# PESOS DE LA FUNCION DE UTILIDAD HEURISTICA
# ---------------------------------------------------------------------------
# Estos pesos determinan la "personalidad" estrategica de la Maquina.
# Ver la explicacion detallada de cada uno en el informe (seccion de
# heuristica) y en los comentarios junto a cada termino dentro de la
# funcion evaluar_heuristica().
PESO_DIFERENCIA_PUNTOS = 1.0       # Importancia base de los puntos ya capturados
PESO_DIFERENCIA_ENERGIA = 0.4      # Importancia de la reserva de energia (supervivencia)
PESO_CERCANIA_PUNTOS = 0.8         # Atraccion hacia casillas de puntos cercanas y valiosas
PESO_CERCANIA_ENERGIA = 0.5        # Atraccion hacia casillas de energia cuando hay poca
PESO_MOVILIDAD = 0.3               # Bonus por tener mas movimientos legales disponibles (libertad)
PESO_BLOQUEO = 0.6                 # Bonus por reducir la movilidad/opciones del rival
PESO_RIESGO_SIN_ENERGIA = 2.5      # Penalizacion fuerte por quedar en riesgo de perder turno (-3 pts)

INFINITO = math.inf


def distancia_caballo_aproximada(origen, destino):
    """
    Estima cuantos "saltos" de caballo se necesitan aproximadamente para
    ir de 'origen' a 'destino', usando una aproximacion rapida basada en
    la distancia de Chebyshev/Manhattan (NO es el numero exacto de saltos
    de caballo, que requeriria BFS; para la heuristica basta con una
    aproximacion barata de calcular, ya que se evalua muchas veces).

    Formula utilizada: se calcula la distancia maxima entre la diferencia
    de filas y columnas, dividida entre 2 (un caballo avanza como maximo
    2 casillas por movimiento en una direccion), nunca menor a 1 si origen
    y destino son distintos.
    """
    if origen == destino:
        return 0
    df = abs(origen[0] - destino[0])
    dc = abs(origen[1] - destino[1])
    aproximacion = max(df, dc) / 2.0
    return max(1.0, aproximacion)


def evaluar_heuristica(estado, jugador_max):
    """
    Funcion de utilidad heuristica que estima que tan favorable es el
    'estado' actual del juego para 'jugador_max' (normalmente la MAQUINA,
    el jugador que el algoritmo Minimax intenta maximizar).

    Devuelve un numero real: valores positivos favorecen a 'jugador_max',
    valores negativos favorecen al rival.

    FACTORES CONSIDERADOS (ver explicacion completa en el informe):
      1) Diferencia de puntos acumulados.
      2) Diferencia de energia disponible (supervivencia).
      3) Cercania ponderada a casillas de puntos no consumidas (ataque).
      4) Cercania a casillas de energia cuando la energia propia es baja.
      5) Movilidad propia (numero de movimientos legales disponibles).
      6) Bloqueo: reduccion de la movilidad del rival.
      7) Riesgo de quedarse sin energia (penalizacion -3 puntos inminente).
    """
    jugador_min = HUMANO if jugador_max == MAQUINA else MAQUINA

    # Si el juego ya termino en este estado, se retorna un valor extremo
    # que refleje claramente quien gano, para que Minimax lo priorice/evite.
    if estado.terminado:
        if estado.ganador == jugador_max:
            return 100000.0 + estado.puntos[jugador_max]
        elif estado.ganador == jugador_min:
            return -100000.0 - estado.puntos[jugador_min]
        else:
            return 0.0  # Empate

    valor = 0.0

    # --- 1) DIFERENCIA DE PUNTOS ACUMULADOS -------------------------------
    diferencia_puntos = estado.puntos[jugador_max] - estado.puntos[jugador_min]
    valor += PESO_DIFERENCIA_PUNTOS * diferencia_puntos

    # --- 2) DIFERENCIA DE ENERGIA DISPONIBLE (supervivencia) --------------
    diferencia_energia = estado.energia[jugador_max] - estado.energia[jugador_min]
    valor += PESO_DIFERENCIA_ENERGIA * diferencia_energia

    # --- 3) CERCANIA A CASILLAS DE PUNTOS (atraccion hacia valor alto) ----
    pos_max = estado.posicion_de(jugador_max)
    pos_min = estado.posicion_de(jugador_min)

    atraccion_puntos_max = 0.0
    atraccion_puntos_min = 0.0
    for casilla, valor_punto in estado.tablero_puntos.items():
        dist_max = distancia_caballo_aproximada(pos_max, casilla)
        dist_min = distancia_caballo_aproximada(pos_min, casilla)
        # Mientras mas valiosa la casilla y mas cerca este, mayor la atraccion.
        atraccion_puntos_max += valor_punto / dist_max
        atraccion_puntos_min += valor_punto / dist_min
    valor += PESO_CERCANIA_PUNTOS * (atraccion_puntos_max - atraccion_puntos_min)

    # --- 4) CERCANIA A CASILLAS DE ENERGIA (mas relevante si hay poca) ----
    # Si la energia propia ya es alta, la urgencia por buscar energia baja;
    # por eso se pondera por un factor inversamente proporcional a la
    # energia actual (a menor energia, mayor urgencia de buscarla).
    urgencia_energia_max = max(0.0, 1.0 - estado.energia[jugador_max] / ENERGIA_REFERENCIA())
    urgencia_energia_min = max(0.0, 1.0 - estado.energia[jugador_min] / ENERGIA_REFERENCIA())

    atraccion_energia_max = 0.0
    atraccion_energia_min = 0.0
    for casilla, valor_energia in estado.tablero_energia.items():
        dist_max = distancia_caballo_aproximada(pos_max, casilla)
        dist_min = distancia_caballo_aproximada(pos_min, casilla)
        atraccion_energia_max += valor_energia / dist_max
        atraccion_energia_min += valor_energia / dist_min

    valor += PESO_CERCANIA_ENERGIA * (
        urgencia_energia_max * atraccion_energia_max
        - urgencia_energia_min * atraccion_energia_min
    )

    # --- 5) MOVILIDAD PROPIA (libertad de accion) -------------------------
    movilidad_max = len(estado.movimientos_legales(jugador_max))
    movilidad_min = len(estado.movimientos_legales(jugador_min))
    valor += PESO_MOVILIDAD * (movilidad_max - movilidad_min)

    # --- 6) BLOQUEO DEL RIVAL ----------------------------------------------
    # Penaliza estados donde el rival tiene muchas opciones y premia
    # estados donde el rival queda con pocos movimientos legales
    # (lo cual puede acercarlo a quedar bloqueado/sin jugadas).
    max_movilidad_posible = 8.0
    bloqueo = (max_movilidad_posible - movilidad_min) - (max_movilidad_posible - movilidad_max)
    valor += PESO_BLOQUEO * bloqueo

    # --- 7) RIESGO DE QUEDAR SIN ENERGIA (penalizacion de -3 puntos) ------
    # Si la energia de un jugador es 0 (no puede ni siquiera moverse una
    # vez mas), esto representa un riesgo inminente de sufrir la
    # penalizacion de -3 puntos en su proximo turno. Se penaliza/premia
    # fuertemente este escenario porque es una perdida "segura" de puntos.
    riesgo_max = PESO_RIESGO_SIN_ENERGIA if estado.energia[jugador_max] <= 0 else 0.0
    riesgo_min = PESO_RIESGO_SIN_ENERGIA if estado.energia[jugador_min] <= 0 else 0.0
    valor += (riesgo_min - riesgo_max)

    return valor


def ENERGIA_REFERENCIA():
    """Valor de referencia (energia inicial) usado para normalizar la urgencia de energia."""
    return 7.0


def minimax(estado, profundidad, alfa, beta, es_turno_de_maquina, jugador_max, jugador_en_turno):
    """
    Algoritmo Minimax con poda Alfa-Beta.

    Parametros:
        estado:              EstadoJuego actual a evaluar/expandir.
        profundidad:         niveles restantes a explorar antes de cortar
                              y aplicar la heuristica (decision imperfecta).
        alfa, beta:          cotas para la poda alfa-beta.
        es_turno_de_maquina: True si en este nodo le toca jugar a la Maquina
                              (jugador maximizador), False si le toca al
                              Humano (jugador minimizador, desde el punto
                              de vista de la Maquina).
        jugador_max:         identificador del jugador que la Maquina
                              representa al maximizar (siempre MAQUINA).
        jugador_en_turno:    de quien es el turno en este nodo especifico
                              (MAQUINA o HUMANO), usado para generar los
                              movimientos legales correctos.

    Retorna:
        (valor_heuristico, mejor_movimiento)
        donde mejor_movimiento es la posicion (fila, col) recomendada,
        o None si no hay movimientos legales disponibles en este nodo.
    """
    # --- CASO BASE: profundidad agotada o juego terminado -----------------
    if estado.terminado or profundidad == 0:
        return evaluar_heuristica(estado, jugador_max), None

    # Si el jugador en turno no tiene energia suficiente, simplemente se
    # simula la penalizacion y se pasa el turno (no hay "movimiento" como tal).
    if not estado.tiene_energia_para_moverse(jugador_en_turno):
        nuevo_estado = estado.clonar()
        nuevo_estado.ejecutar_turno(jugador_en_turno, None)
        valor, _ = minimax(
            nuevo_estado, profundidad - 1, alfa, beta,
            not es_turno_de_maquina, jugador_max,
            nuevo_estado.turno if not nuevo_estado.terminado else jugador_en_turno,
        )
        return valor, None

    movimientos = estado.movimientos_legales(jugador_en_turno)

    # Si no hay movimientos legales (esta bloqueado), se evalua el estado
    # tal cual (es probable que sea estado terminal tras verificar fin de juego).
    if not movimientos:
        estado_copia = estado.clonar()
        estado_copia.verificar_fin_de_juego()
        return evaluar_heuristica(estado_copia, jugador_max), None

    mejor_movimiento = None

    if es_turno_de_maquina:
        mejor_valor = -INFINITO
        for movimiento in movimientos:
            nuevo_estado = estado.clonar()
            nuevo_estado.ejecutar_turno(jugador_en_turno, movimiento)
            siguiente_jugador = nuevo_estado.turno if not nuevo_estado.terminado else jugador_en_turno
            valor, _ = minimax(
                nuevo_estado, profundidad - 1, alfa, beta,
                False, jugador_max, siguiente_jugador,
            )
            if valor > mejor_valor:
                mejor_valor = valor
                mejor_movimiento = movimiento
            alfa = max(alfa, mejor_valor)
            if alfa >= beta:
                break  # Poda Beta
        return mejor_valor, mejor_movimiento
    else:
        mejor_valor = INFINITO
        for movimiento in movimientos:
            nuevo_estado = estado.clonar()
            nuevo_estado.ejecutar_turno(jugador_en_turno, movimiento)
            siguiente_jugador = nuevo_estado.turno if not nuevo_estado.terminado else jugador_en_turno
            valor, _ = minimax(
                nuevo_estado, profundidad - 1, alfa, beta,
                True, jugador_max, siguiente_jugador,
            )
            if valor < mejor_valor:
                mejor_valor = valor
                mejor_movimiento = movimiento
            beta = min(beta, mejor_valor)
            if alfa >= beta:
                break  # Poda Alfa
        return mejor_valor, mejor_movimiento


def elegir_movimiento_maquina(estado, nivel_dificultad):
    """
    Punto de entrada usado por la interfaz grafica: dado el estado actual
    del juego y el nivel de dificultad seleccionado en el menu, calcula
    cual es el mejor movimiento para la Maquina usando Minimax con poda
    Alfa-Beta hasta la profundidad correspondiente al nivel.

    Retorna la posicion (fila, col) elegida, o None si la Maquina no
    tiene movimientos legales disponibles.
    """
    profundidad = PROFUNDIDAD_POR_NIVEL.get(nivel_dificultad, 2)
    _, movimiento = minimax(
        estado, profundidad, -INFINITO, INFINITO,
        True, MAQUINA, MAQUINA,
    )
    return movimiento
