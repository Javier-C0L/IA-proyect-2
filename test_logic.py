import random
from game_logic import EstadoJuego, MAQUINA, HUMANO
from ia_minimax import elegir_movimiento_maquina

random.seed(42)

for partida in range(5):
    estado = EstadoJuego()
    estado.generar_estado_inicial()
    turnos = 0
    max_turnos = 200
    while not estado.terminado and turnos < max_turnos:
        jugador = estado.turno
        if not estado.tiene_energia_para_moverse(jugador):
            estado.ejecutar_turno(jugador, None)
        else:
            movs = estado.movimientos_legales(jugador)
            if not movs:
                estado.verificar_fin_de_juego()
                break
            if jugador == MAQUINA:
                mov = elegir_movimiento_maquina(estado, "AMATEUR")
                if mov is None:
                    mov = random.choice(movs)
            else:
                mov = random.choice(movs)
            estado.ejecutar_turno(jugador, mov)
        turnos += 1
    print(f"Partida {partida+1}: turnos={turnos} terminado={estado.terminado} "
          f"puntos M={estado.puntos[MAQUINA]} H={estado.puntos[HUMANO]} ganador={estado.ganador}")
    assert turnos < max_turnos, "El juego no termino en un numero razonable de turnos"

print("TODAS LAS PARTIDAS DE PRUEBA TERMINARON CORRECTAMENTE")
