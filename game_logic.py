# -*- coding: utf-8 -*-
"""
game_logic.py
==============
Modulo que contiene toda la logica del juego "Knight Energy":
representacion del tablero, generacion aleatoria del estado inicial,
movimientos legales de los caballos (en L), aplicacion de movimientos,
consumo de casillas especiales, penalizaciones por falta de energia
y condiciones de finalizacion del juego.

Este modulo NO depende de la interfaz grafica: puede ser usado tanto
por la GUI (Pygame) como por el motor de IA (Minimax) para simular
estados futuros del juego sin necesidad de dibujar nada en pantalla.
"""

import random
import copy

# ---------------------------------------------------------------------------
# CONSTANTES GENERALES DEL JUEGO
# ---------------------------------------------------------------------------

TAMANO_TABLERO = 8                     # Tablero clasico de ajedrez 8x8
ENERGIA_INICIAL = 7                    # Energia inicial de cada jugador
COSTO_MOVIMIENTO = 1                   # Costo de energia por cada movimiento
PENALIZACION_SIN_ENERGIA = 3           # Puntos que se descuentan si se pierde el turno

VALORES_PUNTOS = [2, 3, 4, 5, 6, 8, 9]      # 7 casillas de puntos (valores unicos)
VALORES_ENERGIA = [2, 3, 4, 5]              # 4 casillas de energia (valores unicos)

# Identificadores de jugador
MAQUINA = "MAQUINA"   # Caballo blanco, inicia siempre la partida
HUMANO = "HUMANO"     # Caballo negro

# Los 8 posibles desplazamientos de un caballo en ajedrez (movimiento en "L")
MOVIMIENTOS_CABALLO = [
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1)
]


class EstadoJuego:
    """
    Representa un estado completo e inmutable-por-copia del juego.

    Atributos:
        tablero_puntos:  dict {(fila, col): valor}   -> casillas de puntos vivas
        tablero_energia: dict {(fila, col): valor}   -> casillas de energia vivas
        pos_maquina:     (fila, col) del caballo blanco (Maquina)
        pos_humano:      (fila, col) del caballo negro (Humano)
        puntos:          dict {MAQUINA: int, HUMANO: int}
        energia:         dict {MAQUINA: int, HUMANO: int}
        turno:           de quien es el turno actual (MAQUINA o HUMANO)
        terminado:       bool, True si el juego ya finalizo
        ganador:         None, MAQUINA, HUMANO o "EMPATE"
        ultimo_mensaje:  texto descriptivo del ultimo evento (para mostrar en UI/log)
    """

    def __init__(self):
        self.tablero_puntos = {}
        self.tablero_energia = {}
        self.pos_maquina = None
        self.pos_humano = None
        self.puntos = {MAQUINA: 0, HUMANO: 0}
        self.energia = {MAQUINA: ENERGIA_INICIAL, HUMANO: ENERGIA_INICIAL}
        self.turno = MAQUINA  # La maquina siempre inicia la partida
        self.terminado = False
        self.ganador = None
        self.ultimo_mensaje = ""

    # -----------------------------------------------------------------
    # COPIA PROFUNDA (necesaria para que Minimax pueda simular sin
    # alterar el estado real del juego que se esta jugando en pantalla)
    # -----------------------------------------------------------------
    def clonar(self):
        """Devuelve una copia profunda independiente de este estado."""
        return copy.deepcopy(self)

    # -----------------------------------------------------------------
    # GENERACION ALEATORIA DEL ESTADO INICIAL
    # -----------------------------------------------------------------
    def generar_estado_inicial(self):
        """
        Coloca de forma aleatoria, sin que se repitan casillas:
          - El caballo de la Maquina (blanco)
          - El caballo del Humano (negro)
          - Las 7 casillas de puntos (valores 2,3,4,5,6,8,9)
          - Las 4 casillas de energia (valores 2,3,4,5)
        Todas estas posiciones son distintas entre si.
        """
        todas_las_casillas = [
            (f, c) for f in range(TAMANO_TABLERO) for c in range(TAMANO_TABLERO)
        ]
        random.shuffle(todas_las_casillas)

        # Se reparten posiciones unicas: 2 caballos + 7 puntos + 4 energia = 13 casillas
        idx = 0
        self.pos_maquina = todas_las_casillas[idx]; idx += 1
        self.pos_humano = todas_las_casillas[idx]; idx += 1

        self.tablero_puntos = {}
        for valor in VALORES_PUNTOS:
            self.tablero_puntos[todas_las_casillas[idx]] = valor
            idx += 1

        self.tablero_energia = {}
        for valor in VALORES_ENERGIA:
            self.tablero_energia[todas_las_casillas[idx]] = valor
            idx += 1

    # -----------------------------------------------------------------
    # UTILIDADES DE POSICION
    # -----------------------------------------------------------------
    def posicion_de(self, jugador):
        """Devuelve la posicion (fila, col) actual del caballo del jugador dado."""
        return self.pos_maquina if jugador == MAQUINA else self.pos_humano

    def posicion_rival(self, jugador):
        """Devuelve la posicion del caballo contrario al jugador dado."""
        return self.pos_humano if jugador == MAQUINA else self.pos_maquina

    def establecer_posicion(self, jugador, nueva_pos):
        """Actualiza la posicion del caballo del jugador indicado."""
        if jugador == MAQUINA:
            self.pos_maquina = nueva_pos
        else:
            self.pos_humano = nueva_pos

    @staticmethod
    def dentro_del_tablero(pos):
        """Verifica que una posicion (fila, col) este dentro de los limites 8x8."""
        f, c = pos
        return 0 <= f < TAMANO_TABLERO and 0 <= c < TAMANO_TABLERO

    # -----------------------------------------------------------------
    # MOVIMIENTOS LEGALES
    # -----------------------------------------------------------------
    def movimientos_legales(self, jugador):
        """
        Calcula todas las casillas a las que el caballo del 'jugador' puede
        moverse legalmente en este instante:
          - El movimiento debe respetar la forma de "L" del ajedrez.
          - Debe estar dentro del tablero.
          - No puede caer en la casilla donde esta el caballo rival
            (dos caballos no pueden ocupar la misma casilla).

        Nota: la disponibilidad de energia NO se valida aqui, porque eso
        determina si el jugador PIERDE EL TURNO (no si el movimiento es
        ilegal); esa logica se maneja en aplicar_movimiento / el bucle de turno.
        """
        fila, col = self.posicion_de(jugador)
        pos_rival = self.posicion_rival(jugador)
        legales = []
        for df, dc in MOVIMIENTOS_CABALLO:
            nueva_pos = (fila + df, col + dc)
            if self.dentro_del_tablero(nueva_pos) and nueva_pos != pos_rival:
                legales.append(nueva_pos)
        return legales

    def tiene_energia_para_moverse(self, jugador):
        """Un jugador necesita al menos 1 unidad de energia para mover."""
        return self.energia[jugador] >= COSTO_MOVIMIENTO

    def puede_jugar(self, jugador):
        """
        Un jugador 'puede jugar' en este turno si tiene energia suficiente
        Y ademas tiene al menos un movimiento legal disponible.
        (Si no tiene energia, more adelante se aplicara la penalizacion,
        pero para efectos de detectar el FIN DEL JUEGO, lo relevante es si
        existe algun movimiento legal posible considerando la energia).
        """
        if not self.tiene_energia_para_moverse(jugador):
            return False
        return len(self.movimientos_legales(jugador)) > 0

    # -----------------------------------------------------------------
    # APLICAR UN MOVIMIENTO (Y CONSUMIR CASILLAS ESPECIALES)
    # -----------------------------------------------------------------
    def aplicar_movimiento(self, jugador, nueva_pos):
        """
        Mueve el caballo del jugador a 'nueva_pos', cobra el costo de
        energia, y si la casilla contiene puntos o energia, los otorga
        y la casilla se consume (queda vacia para siempre).

        Devuelve un texto descriptivo del evento ocurrido (para loguear
        en la interfaz).
        """
        self.establecer_posicion(jugador, nueva_pos)
        self.energia[jugador] -= COSTO_MOVIMIENTO

        mensaje = f"{jugador} se mueve a {nueva_pos}."

        if nueva_pos in self.tablero_puntos:
            valor = self.tablero_puntos.pop(nueva_pos)
            self.puntos[jugador] += valor
            mensaje += f" ¡Obtiene {valor} puntos!"

        if nueva_pos in self.tablero_energia:
            valor = self.tablero_energia.pop(nueva_pos)
            self.energia[jugador] += valor
            mensaje += f" ¡Recupera {valor} de energia!"

        self.ultimo_mensaje = mensaje
        return mensaje

    def aplicar_penalizacion_sin_energia(self, jugador):
        """
        Aplica la penalizacion cuando un jugador no tiene energia
        suficiente para moverse en su turno: pierde el turno y se le
        descuentan 3 puntos (pueden quedar en negativo, no hay limite inferior
        especificado en el enunciado).
        """
        self.puntos[jugador] -= PENALIZACION_SIN_ENERGIA
        self.ultimo_mensaje = (
            f"{jugador} no tiene energia suficiente para moverse. "
            f"Pierde el turno y se le descuentan {PENALIZACION_SIN_ENERGIA} puntos."
        )
        return self.ultimo_mensaje

    # -----------------------------------------------------------------
    # CONDICIONES DE FINALIZACION DEL JUEGO
    # -----------------------------------------------------------------
    def quedan_casillas_de_puntos(self):
        """True si todavia existe al menos una casilla de puntos sin consumir."""
        return len(self.tablero_puntos) > 0

    def algun_jugador_puede_moverse(self):
        """
        True si AL MENOS uno de los dos jugadores tiene movimientos legales
        disponibles (considerando su energia actual).
        """
        return self.puede_jugar(MAQUINA) or self.puede_jugar(HUMANO)

    def verificar_fin_de_juego(self):
        """
        Revisa las dos condiciones de finalizacion especificadas:
          1) Ya no quedan casillas con puntos en el tablero.
          2) Ninguno de los dos jugadores puede realizar movimientos legales.

        Si el juego termina, fija self.terminado=True y calcula el ganador
        (quien tenga mas puntos) o EMPATE si hay igualdad.
        """
        sin_puntos_en_tablero = not self.quedan_casillas_de_puntos()
        nadie_puede_moverse = not self.algun_jugador_puede_moverse()

        if sin_puntos_en_tablero or nadie_puede_moverse:
            self.terminado = True
            if self.puntos[MAQUINA] > self.puntos[HUMANO]:
                self.ganador = MAQUINA
            elif self.puntos[HUMANO] > self.puntos[MAQUINA]:
                self.ganador = HUMANO
            else:
                self.ganador = "EMPATE"
        return self.terminado

    # -----------------------------------------------------------------
    # AVANZAR UN TURNO COMPLETO (usado tanto por la GUI como por Minimax)
    # -----------------------------------------------------------------
    def jugador_contrario(self, jugador):
        return HUMANO if jugador == MAQUINA else MAQUINA

    def ejecutar_turno(self, jugador, nueva_pos=None):
        """
        Ejecuta un turno completo para 'jugador':
          - Si no tiene energia para moverse, aplica la penalizacion.
          - Si tiene energia pero no hay movimientos legales, no hace nada
            (la deteccion de fin de juego se encarga de este caso).
          - Si se proporciona 'nueva_pos', se aplica ese movimiento.
        Luego cambia el turno al otro jugador y verifica fin de juego.
        """
        if not self.tiene_energia_para_moverse(jugador):
            self.aplicar_penalizacion_sin_energia(jugador)
        elif nueva_pos is not None:
            self.aplicar_movimiento(jugador, nueva_pos)

        self.verificar_fin_de_juego()
        if not self.terminado:
            self.turno = self.jugador_contrario(jugador)
        return self.terminado
