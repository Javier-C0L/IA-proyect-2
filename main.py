# -*- coding: utf-8 -*-
"""
main.py
=======
Interfaz grafica (GUI) del juego "Knight Energy", construida con Pygame.

Este modulo es el punto de entrada de la aplicacion (ejecutar:
    python main.py
) y se encarga de:
  - Mostrar la pantalla de bienvenida con seleccion de dificultad.
  - Dibujar el tablero 8x8, los caballos, las casillas de puntos/energia.
  - Mostrar el panel lateral con el marcador de puntos y energia.
  - Resaltar (con color translucido) las casillas a las que el Humano
    puede moverse legalmente durante su turno.
  - Gestionar los clics del usuario para mover su caballo.
  - Invocar a la IA (Minimax) para que la Maquina decida su movimiento.
  - Mostrar la pantalla final con el resultado del juego.

Todo el texto en pantalla y los comentarios del codigo estan en espanol,
segun lo solicitado en las especificaciones del proyecto.
"""

import sys
import pygame

from game_logic import (
    EstadoJuego, MAQUINA, HUMANO, TAMANO_TABLERO,
)
from ia_minimax import elegir_movimiento_maquina, PROFUNDIDAD_POR_NIVEL

# ---------------------------------------------------------------------------
# CONFIGURACION VISUAL GENERAL
# ---------------------------------------------------------------------------
ANCHO_TABLERO = 640                 # Area cuadrada del tablero (8 casillas de 80px)
TAMANO_CASILLA = ANCHO_TABLERO // TAMANO_TABLERO
ANCHO_PANEL = 320                   # Panel lateral derecho con el marcador
ANCHO_VENTANA = ANCHO_TABLERO + ANCHO_PANEL
ALTO_VENTANA = ANCHO_TABLERO
FPS = 30

# Paleta de colores
COLOR_CASILLA_CLARA = (70, 80, 95)
COLOR_CASILLA_OSCURA = (118, 150, 86)
COLOR_BORDE = (40, 40, 40)
COLOR_PANEL_FONDO = (30, 30, 35)
COLOR_TEXTO_CLARO = (100, 225, 238)
COLOR_TEXTO_DORADO = (255, 205, 60)
COLOR_TEXTO_VERDE = (110, 220, 140)
COLOR_TEXTO_ROJO = (230, 90, 90)
COLOR_RESALTADO = (90, 170, 255, 130)     # Azul translucido para movimientos legales
COLOR_SELECCION = (255, 235, 90, 150)     # Amarillo translucido para casilla seleccionada
COLOR_BOTON = (70, 70, 90)
COLOR_BOTON_HOVER = (100, 100, 130)
COLOR_FONDO_MENU = (22, 22, 28)

FUENTE_NOMBRE = "freesansbold"


class JuegoKnightEnergy:
    """
    Clase principal que controla el ciclo de vida completo de la
    aplicacion: menu de bienvenida, partida en curso y pantalla final.
    """

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Knight Energy")
        self.pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        self.reloj = pygame.time.Clock()

        self.fuente_titulo = pygame.font.SysFont(FUENTE_NOMBRE, 40)
        self.fuente_subtitulo = pygame.font.SysFont(FUENTE_NOMBRE, 22)
        self.fuente_texto = pygame.font.SysFont(FUENTE_NOMBRE, 18)
        self.fuente_casilla = pygame.font.SysFont(FUENTE_NOMBRE, 16)
        self.fuente_grande = pygame.font.SysFont(FUENTE_NOMBRE, 48)

        # Estado de la aplicacion: "MENU", "JUGANDO", "FIN"
        self.pantalla_actual = "MENU"
        self.nivel_dificultad = "AMATEUR"

        self.estado = None              # Instancia de EstadoJuego activa
        self.casilla_seleccionada = None
        self.movimientos_resaltados = []
        self.mensaje_log = "Bienvenido a Knight Energy."
        self.esperando_maquina = False
        self.contador_pausa_maquina = 0

    # =======================================================================
    # BUCLE PRINCIPAL
    # =======================================================================
    def ejecutar(self):
        ejecutando = True
        while ejecutando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    self.manejar_clic(evento.pos)

            if self.pantalla_actual == "MENU":
                self.dibujar_menu()
            elif self.pantalla_actual == "JUGANDO":
                self.actualizar_logica_juego()
                self.dibujar_juego()
            elif self.pantalla_actual == "FIN":
                self.dibujar_pantalla_fin()

            pygame.display.flip()
            self.reloj.tick(FPS)

        pygame.quit()
        sys.exit()

    # =======================================================================
    # PANTALLA DE BIENVENIDA / MENU DE DIFICULTAD
    # =======================================================================
    def rectangulos_botones_menu(self):
        """Define y devuelve los rectangulos clicables de los 3 botones de nivel."""
        ancho_boton, alto_boton = 320, 60
        x = ANCHO_VENTANA // 2 - ancho_boton // 2
        y_inicial = 260
        espacio = 80
        niveles = ["PRINCIPIANTE", "AMATEUR", "EXPERTO"]
        botones = {}
        for i, nivel in enumerate(niveles):
            rect = pygame.Rect(x, y_inicial + i * espacio, ancho_boton, alto_boton)
            botones[nivel] = rect
        return botones

    def dibujar_menu(self):
        self.pantalla.fill(COLOR_FONDO_MENU)

        titulo = self.fuente_titulo.render("KNIGHT ENERGY", True, COLOR_TEXTO_DORADO)
        self.pantalla.blit(titulo, (ANCHO_VENTANA // 2 - titulo.get_width() // 2, 90))

        subtitulo = self.fuente_subtitulo.render(
            "Selecciona el nivel de dificultad", True, COLOR_TEXTO_CLARO
        )
        self.pantalla.blit(subtitulo, (ANCHO_VENTANA // 2 - subtitulo.get_width() // 2, 170))

        mouse_pos = pygame.mouse.get_pos()
        botones = self.rectangulos_botones_menu()
        descripciones = {
            "PRINCIPIANTE": "Minimax 2 ",
            "AMATEUR": "Minimax 4 ",
            "EXPERTO": "Minimax 6 ",
        }

        for nivel, rect in botones.items():
            color = COLOR_BOTON_HOVER if rect.collidepoint(mouse_pos) else COLOR_BOTON
            pygame.draw.rect(self.pantalla, color, rect, border_radius=10)
            pygame.draw.rect(self.pantalla, COLOR_TEXTO_CLARO, rect, width=2, border_radius=10)

            texto_nivel = self.fuente_subtitulo.render(nivel, True, COLOR_TEXTO_CLARO)
            self.pantalla.blit(
                texto_nivel,
                (rect.centerx - texto_nivel.get_width() // 2, rect.y + 8),
            )
            texto_desc = self.fuente_texto.render(descripciones[nivel], True, (190, 190, 190))
            self.pantalla.blit(
                texto_desc,
                (rect.centerx - texto_desc.get_width() // 2, rect.y + 34),
            )

        pie = self.fuente_texto.render(
            "La Maquina (caballo blanco) inicia siempre la partida.",
            True, (160, 160, 160),
        )
        self.pantalla.blit(pie, (ANCHO_VENTANA // 2 - pie.get_width() // 2, 540))

    def manejar_clic_menu(self, pos):
        botones = self.rectangulos_botones_menu()
        for nivel, rect in botones.items():
            if rect.collidepoint(pos):
                self.nivel_dificultad = nivel
                self.iniciar_nueva_partida()
                return

    # =======================================================================
    # INICIO / REINICIO DE PARTIDA
    # =======================================================================
    def iniciar_nueva_partida(self):
        self.estado = EstadoJuego()
        self.estado.generar_estado_inicial()
        self.casilla_seleccionada = None
        self.movimientos_resaltados = []
        self.mensaje_log = (
            f"Nivel: {self.nivel_dificultad}. "
            f"La Maquina (blanco) inicia la partida."
        )
        self.esperando_maquina = True
        self.contador_pausa_maquina = 0
        self.pantalla_actual = "JUGANDO"

    # =======================================================================
    # MANEJO DE CLICkS SEGUN LA PANTALLA ACTUAL
    # =======================================================================
    def manejar_clic(self, pos):
        if self.pantalla_actual == "MENU":
            self.manejar_clic_menu(pos)
        elif self.pantalla_actual == "JUGANDO":
            self.manejar_clic_tablero(pos)
        elif self.pantalla_actual == "FIN":
            # Cualquier clic en la pantalla final regresa al menu principal
            self.pantalla_actual = "MENU"

    def manejar_clic_tablero(self, pos):
        """
        Gestiona los clicks del Humano sobre el tablero durante su turno.
        Si hace click en su propio caballo, se calculan y resaltan sus
        movimientos legales. Si hace click en una casilla resaltada, se
        ejecuta el movimiento.
        """
        if self.estado.terminado or self.estado.turno != HUMANO or self.esperando_maquina:
            return
        if pos[0] >= ANCHO_TABLERO:
            return  # Clic fuera del area del tablero (en el panel lateral)

        col = pos[0] // TAMANO_CASILLA
        fila = pos[1] // TAMANO_CASILLA
        casilla = (fila, col)

        if casilla == self.estado.pos_humano:
            # Click sobre el propio caballo: (re)calcular movimientos legales
            self.casilla_seleccionada = casilla
            if self.estado.tiene_energia_para_moverse(HUMANO):
                self.movimientos_resaltados = self.estado.movimientos_legales(HUMANO)
            else:
                self.movimientos_resaltados = []
            return

        if casilla in self.movimientos_resaltados:
            self.ejecutar_turno_humano(casilla)

    # =======================================================================
    # LOGICA DE TURNOS (HUMANO Y MAQUINA)
    # =======================================================================
    def actualizar_logica_juego(self):
        """
        Se llama en cada frame mientras la pantalla actual es 'JUGANDO'.
        - Si es el turno del "Humano" y tiene energia, se auto-resaltan sus
          movimientos legales (guia de movimiento activa para limitar errores) 
          si aun no se ha seleccionado nada.
        - Si el Humano no tiene energia, se aplica automaticamente la
          penalizacion y se cede el turno.
        - Si es el turno de la Maquina, se invoca a la IA tras una breve
          pausa visual, para que el usuario pueda seguir la partida.
        """
        if self.estado is None or self.estado.terminado:
            if self.estado is not None and self.estado.terminado:
                self.pantalla_actual = "FIN"
            return

        if self.estado.turno == HUMANO and not self.esperando_maquina:
            if not self.estado.tiene_energia_para_moverse(HUMANO):
                # Penalizacion automatica por falta de energia
                self.estado.ejecutar_turno(HUMANO, None)
                self.mensaje_log = self.estado.ultimo_mensaje
                self.casilla_seleccionada = None
                self.movimientos_resaltados = []
                if self.estado.terminado:
                    self.pantalla_actual = "FIN"
                else:
                    self.esperando_maquina = True
                    self.contador_pausa_maquina = 0
            elif self.casilla_seleccionada is None:
                # Guia de movimiento activa automatica al iniciar el turno
                self.casilla_seleccionada = self.estado.pos_humano
                self.movimientos_resaltados = self.estado.movimientos_legales(HUMANO)

        elif self.estado.turno == MAQUINA:
            self.procesar_turno_maquina()

    def ejecutar_turno_humano(self, nueva_pos):
        """Aplica el movimiento elegido por el Humano y cede el turno a la Maquina."""
        self.estado.ejecutar_turno(HUMANO, nueva_pos)
        self.mensaje_log = self.estado.ultimo_mensaje
        self.casilla_seleccionada = None
        self.movimientos_resaltados = []

        if self.estado.terminado:
            self.pantalla_actual = "FIN"
        else:
            self.esperando_maquina = True
            self.contador_pausa_maquina = 0

    def procesar_turno_maquina(self):
        """
        Gestiona el turno de la Maquina: aplica una pequena pausa visual
        (para que el usuario perciba que la IA "esta pensando") y luego
        calcula y ejecuta su mejor movimiento mediante Minimax.
        """
        # Pequena pausa en frames para que la transicion no sea instantanea
        self.contador_pausa_maquina += 1
        if self.contador_pausa_maquina < int(FPS * 0.4):
            return

        if not self.estado.tiene_energia_para_moverse(MAQUINA):
            self.estado.ejecutar_turno(MAQUINA, None)
            self.mensaje_log = self.estado.ultimo_mensaje
        else:
            movimiento = elegir_movimiento_maquina(self.estado, self.nivel_dificultad)
            if movimiento is None:
                # No deberia ocurrir si hay movimientos legales, pero se
                # protege el caso limite cediendo el turno sin moverse.
                self.estado.verificar_fin_de_juego()
                if not self.estado.terminado:
                    self.estado.turno = HUMANO
            else:
                self.estado.ejecutar_turno(MAQUINA, movimiento)
                self.mensaje_log = self.estado.ultimo_mensaje

        self.esperando_maquina = False
        self.contador_pausa_maquina = 0

        if self.estado.terminado:
            self.pantalla_actual = "FIN"

    # =======================================================================
    # DIBUJO DEL TABLERO Y EL PANEL LATERAL
    # =======================================================================
    def dibujar_juego(self):
        self.pantalla.fill((15, 15, 18))
        self.dibujar_tablero()
        self.dibujar_resaltados()
        self.dibujar_casillas_especiales()
        self.dibujar_caballos()
        self.dibujar_panel_lateral()

    def dibujar_tablero(self):
        for fila in range(TAMANO_TABLERO):
            for col in range(TAMANO_TABLERO):
                color = COLOR_CASILLA_CLARA if (fila + col) % 2 == 0 else COLOR_CASILLA_OSCURA
                rect = pygame.Rect(
                    col * TAMANO_CASILLA, fila * TAMANO_CASILLA,
                    TAMANO_CASILLA, TAMANO_CASILLA,
                )
                pygame.draw.rect(self.pantalla, color, rect)
        pygame.draw.rect(
            self.pantalla, COLOR_BORDE, pygame.Rect(0, 0, ANCHO_TABLERO, ANCHO_TABLERO), width=3
        )

    def dibujar_resaltados(self):
        """
        Dibuja, con una superficie translucida, la casilla seleccionada
        (amarillo) y todas las casillas a las que el caballo puede
        moverse legalmente en este instante (azul translucido). Esta es
        la "guia de movimiento activa" exigida en las especificaciones.
        """
        if self.casilla_seleccionada is not None and self.estado.turno == HUMANO:
            superficie = pygame.Surface((TAMANO_CASILLA, TAMANO_CASILLA), pygame.SRCALPHA)
            superficie.fill(COLOR_SELECCION)
            fila, col = self.casilla_seleccionada
            self.pantalla.blit(superficie, (col * TAMANO_CASILLA, fila * TAMANO_CASILLA))

        for (fila, col) in self.movimientos_resaltados:
            superficie = pygame.Surface((TAMANO_CASILLA, TAMANO_CASILLA), pygame.SRCALPHA)
            superficie.fill(COLOR_RESALTADO)
            self.pantalla.blit(superficie, (col * TAMANO_CASILLA, fila * TAMANO_CASILLA))
            # Pequeno circulo central para reforzar visualmente la casilla disponible
            centro = (
                col * TAMANO_CASILLA + TAMANO_CASILLA // 2,
                fila * TAMANO_CASILLA + TAMANO_CASILLA // 2,
            )
            pygame.draw.circle(self.pantalla, (255, 255, 255), centro, 8)

    def dibujar_casillas_especiales(self):
        """Dibuja las casillas de puntos (estrella dorada) y energia (rayo verde)."""
        for (fila, col), valor in self.estado.tablero_puntos.items():
            self.dibujar_estrella(fila, col, valor)
        for (fila, col), valor in self.estado.tablero_energia.items():
            self.dibujar_rayo(fila, col, valor)

    def dibujar_estrella(self, fila, col, valor):
        cx = col * TAMANO_CASILLA + TAMANO_CASILLA // 2
        cy = fila * TAMANO_CASILLA + TAMANO_CASILLA // 2
        radio_ext, radio_int = 26, 11
        puntos = []
        for i in range(10):
            angulo = -90 + i * 36
            radio = radio_ext if i % 2 == 0 else radio_int
            import math
            x = cx + radio * math.cos(math.radians(angulo))
            y = cy + radio * math.sin(math.radians(angulo))
            puntos.append((x, y))
        pygame.draw.polygon(self.pantalla, COLOR_TEXTO_DORADO, puntos)
        pygame.draw.polygon(self.pantalla, (140, 100, 0), puntos, width=2)

        texto = self.fuente_casilla.render(str(valor), True, (40, 30, 0))
        self.pantalla.blit(texto, (cx - texto.get_width() // 2, cy - texto.get_height() // 2))

    def dibujar_rayo(self, fila, col, valor):
        cx = col * TAMANO_CASILLA + TAMANO_CASILLA // 2
        cy = fila * TAMANO_CASILLA + TAMANO_CASILLA // 2
        # Forma simple de rayo usando un poligono
        puntos = [
            (cx - 6, cy - 26), (cx + 10, cy - 4), (cx - 2, cy - 4),
            (cx + 6, cy + 26), (cx - 12, cy + 4), (cx - 2, cy + 4),
        ]
        pygame.draw.polygon(self.pantalla, (90, 220, 100), puntos)
        pygame.draw.polygon(self.pantalla, (20, 110, 30), puntos, width=2)

        texto = self.fuente_casilla.render(str(valor), True, (255, 255, 255))
        self.pantalla.blit(texto, (cx + 16, cy - texto.get_height() // 2))

    def dibujar_caballos(self):
        """
        Dibuja los caballos como circulos solidos con una inicial
        distintiva ('M' para Maquina/blanco, 'H' para Humano/negro),
        evitando depender de fuentes con simbolos de ajedrez unicode
        que podrian no estar disponibles en todos los sistemas.
        """
        self.dibujar_caballo(self.estado.pos_maquina, (250, 250, 250), (30, 30, 30), "M")
        self.dibujar_caballo(self.estado.pos_humano, (35, 35, 35), (250, 250, 250), "H")

    def dibujar_caballo(self, pos, color_relleno, color_texto, letra):
        fila, col = pos
        cx = col * TAMANO_CASILLA + TAMANO_CASILLA // 2
        cy = fila * TAMANO_CASILLA + TAMANO_CASILLA // 2
        pygame.draw.circle(self.pantalla, color_relleno, (cx, cy), 28)
        pygame.draw.circle(self.pantalla, (10, 10, 10), (cx, cy), 28, width=2)
        texto = self.fuente_subtitulo.render(letra, True, color_texto)
        self.pantalla.blit(texto, (cx - texto.get_width() // 2, cy - texto.get_height() // 2))

    # -----------------------------------------------------------------------
    # PANEL LATERAL: MARCADOR EN TIEMPO REAL
    # -----------------------------------------------------------------------
    def dibujar_panel_lateral(self):
        rect_panel = pygame.Rect(ANCHO_TABLERO, 0, ANCHO_PANEL, ALTO_VENTANA)
        pygame.draw.rect(self.pantalla, COLOR_PANEL_FONDO, rect_panel)

        x_margen = ANCHO_TABLERO + 24
        y = 30

        titulo = self.fuente_titulo.render("Knight", True, COLOR_TEXTO_DORADO)
        self.pantalla.blit(titulo, (x_margen, y))
        y += 36
        titulo2 = self.fuente_titulo.render("Energy", True, COLOR_TEXTO_DORADO)
        self.pantalla.blit(titulo2, (x_margen, y))
        y += 60

        nivel_texto = self.fuente_texto.render(
            f"Nivel: {self.nivel_dificultad}  (prof. {PROFUNDIDAD_POR_NIVEL[self.nivel_dificultad]})",
            True, (180, 180, 180),
        )
        self.pantalla.blit(nivel_texto, (x_margen, y))
        y += 40

        # --- Marcador de la Maquina ---
        y = self.dibujar_tarjeta_jugador(
            x_margen, y, "MAQUINA (blanco)", self.estado.puntos[MAQUINA],
            self.estado.energia[MAQUINA], es_turno=self.estado.turno == MAQUINA,
        )
        y += 20

        # --- Marcador del Humano ---
        y = self.dibujar_tarjeta_jugador(
            x_margen, y, "HUMANO (negro)", self.estado.puntos[HUMANO],
            self.estado.energia[HUMANO], es_turno=self.estado.turno == HUMANO,
        )
        y += 30

        # --- Casillas de puntos restantes ---
        restantes_puntos = self.fuente_texto.render(
            f"Casillas de puntos restantes: {len(self.estado.tablero_puntos)}",
            True, COLOR_TEXTO_CLARO,
        )
        self.pantalla.blit(restantes_puntos, (x_margen, y))
        y += 26
        restantes_energia = self.fuente_texto.render(
            f"Casillas de energia restantes: {len(self.estado.tablero_energia)}",
            True, COLOR_TEXTO_CLARO,
        )
        self.pantalla.blit(restantes_energia, (x_margen, y))
        y += 40

        # --- Mensaje / log del ultimo evento ---
        self.dibujar_texto_envuelto(self.mensaje_log, x_margen, y, ANCHO_PANEL - 48)

        if self.esperando_maquina and self.estado.turno == MAQUINA:
            pensando = self.fuente_texto.render("La Maquina esta pensando...", True, COLOR_TEXTO_VERDE)
            self.pantalla.blit(pensando, (x_margen, ALTO_VENTANA - 50))
        elif self.estado.turno == HUMANO and not self.estado.terminado:
            self.dibujar_texto_envuelto(
                "Tu turno: haz clic en tu caballo (H) y luego en una casilla resaltada.",
                x_margen, ALTO_VENTANA - 70, ANCHO_PANEL - 48,
            )

    def dibujar_tarjeta_jugador(self, x, y, nombre, puntos, energia, es_turno):
        ancho_tarjeta = ANCHO_PANEL - 48
        alto_tarjeta = 90
        rect = pygame.Rect(x, y, ancho_tarjeta, alto_tarjeta)
        color_borde = COLOR_TEXTO_VERDE if es_turno else (70, 70, 80)
        pygame.draw.rect(self.pantalla, (45, 45, 52), rect, border_radius=8)
        pygame.draw.rect(self.pantalla, color_borde, rect, width=2, border_radius=8)

        nombre_render = self.fuente_subtitulo.render(nombre, True, COLOR_TEXTO_CLARO)
        self.pantalla.blit(nombre_render, (x + 12, y + 8))

        if es_turno:
            indicador = self.fuente_texto.render("(Turno actual)", True, COLOR_TEXTO_VERDE)
            self.pantalla.blit(indicador, (x + 12, y + 32))
            y_offset_extra = 0
        else:
            y_offset_extra = -16

        puntos_render = self.fuente_texto.render(f"Puntos: {puntos}", True, COLOR_TEXTO_DORADO)
        self.pantalla.blit(puntos_render, (x + 12, y + 52 + y_offset_extra))

        color_energia = COLOR_TEXTO_VERDE if energia > 0 else COLOR_TEXTO_ROJO
        energia_render = self.fuente_texto.render(f"Energia: {energia}", True, color_energia)
        self.pantalla.blit(energia_render, (x + 160, y + 52 + y_offset_extra))

        return y + alto_tarjeta

    def dibujar_texto_envuelto(self, texto, x, y, ancho_maximo):
        """Renderiza un texto largo partiendolo en multiples lineas segun el ancho disponible."""
        palabras = texto.split(" ")
        lineas = []
        linea_actual = ""
        for palabra in palabras:
            prueba = (linea_actual + " " + palabra).strip()
            if self.fuente_texto.size(prueba)[0] <= ancho_maximo:
                linea_actual = prueba
            else:
                lineas.append(linea_actual)
                linea_actual = palabra
        if linea_actual:
            lineas.append(linea_actual)

        for i, linea in enumerate(lineas):
            render = self.fuente_texto.render(linea, True, (210, 210, 210))
            self.pantalla.blit(render, (x, y + i * 22))

    # =======================================================================
    # PANTALLA DE FIN DE JUEGO
    # =======================================================================
    def dibujar_pantalla_fin(self):
        self.pantalla.fill(COLOR_FONDO_MENU)

        if self.estado.ganador == "EMPATE":
            texto_resultado = "¡EMPATE!"
            color_resultado = COLOR_TEXTO_CLARO
        elif self.estado.ganador == MAQUINA:
            texto_resultado = "¡GANA LA MAQUINA!"
            color_resultado = COLOR_TEXTO_ROJO
        else:
            texto_resultado = "¡GANA EL HUMANO!"
            color_resultado = COLOR_TEXTO_VERDE

        render_resultado = self.fuente_grande.render(texto_resultado, True, color_resultado)
        self.pantalla.blit(
            render_resultado,
            (ANCHO_VENTANA // 2 - render_resultado.get_width() // 2, 180),
        )

        marcador_final = self.fuente_subtitulo.render(
            f"Maquina: {self.estado.puntos[MAQUINA]} puntos    "
            f"Humano: {self.estado.puntos[HUMANO]} puntos",
            True, COLOR_TEXTO_CLARO,
        )
        self.pantalla.blit(
            marcador_final,
            (ANCHO_VENTANA // 2 - marcador_final.get_width() // 2, 270),
        )

        nivel_final = self.fuente_texto.render(
            f"Nivel jugado: {self.nivel_dificultad}", True, (180, 180, 180)
        )
        self.pantalla.blit(
            nivel_final, (ANCHO_VENTANA // 2 - nivel_final.get_width() // 2, 320)
        )

        instruccion = self.fuente_texto.render(
            "Haz clic en cualquier lugar para volver al menu principal.",
            True, (170, 170, 170),
        )
        self.pantalla.blit(
            instruccion, (ANCHO_VENTANA // 2 - instruccion.get_width() // 2, 420)
        )


def main():
    juego = JuegoKnightEnergy()
    juego.ejecutar()


if __name__ == "__main__":
    main()
