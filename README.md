# Knight Energy

Juego de estrategia entre la **Máquina** (caballo blanco, IA con Minimax) y el
**Humano** (caballo negro), desarrollado en Python con **Pygame**.

## Requisitos

- Python 3.8 o superior
- Pygame

Instalar Pygame (si no lo tienes):

```bash
pip install pygame
```

## Ejecución

```bash
python main.py
```

## Estructura del proyecto

```
knight_energy/
├── main.py                     # Interfaz gráfica (Pygame): menú, tablero, panel, fin de juego
├── game_logic.py                # Lógica pura del juego: tablero, reglas, movimientos, fin de juego
├── ia_minimax.py                 # IA: Minimax con poda Alfa-Beta + función heurística
└── test_logic.py                  # Script de pruebas automáticas (simula partidas completas)
```

## Cómo jugar

1. Al iniciar, selecciona uno de los 3 niveles de dificultad (Principiante,
   Amateur o Experto). Esto define la profundidad del árbol Minimax que usará
   la Máquina (2, 4 o 6 respectivamente).
2. La Máquina (caballo blanco, letra "M") siempre mueve primero.
3. En tu turno (caballo negro, letra "H"), las casillas a las que puedes
   moverte legalmente se resaltan automáticamente en azul translúcido; tu
   caballo se resalta en amarillo. Haz clic en cualquiera de las casillas
   azules para mover.
4. Las casillas doradas con número son casillas de puntos (★); las verdes con
   número son casillas de energía (⚡). Al caer en ellas se consumen.
5. Si no tienes energía suficiente para moverte (menos de 1), pierdes el turno
   automáticamente y se te descuentan 3 puntos.
6. El juego termina cuando se agotan las casillas de puntos o cuando ningún
   jugador puede moverse. Gana quien tenga más puntos.

## Pruebas de validación

El archivo `test_logic.py` simula varias partidas completas (Máquina con
Minimax vs. jugador aleatorio) sin usar la interfaz gráfica, para validar que
las reglas y la IA funcionan correctamente y que el juego siempre termina.
Ejecútalo con:

```bash
python test_logic.py
```
