"""
modelo.py
----------
Lógica pura del juego Buscaminas (Minesweeper).

Este módulo NO contiene código de interfaz (ni consola, ni gráfica).
Esto permite que la lógica se pueda probar de forma aislada (TDD)
y que se pueda reutilizar con distintas interfaces (consola, Tkinter, web, etc).
"""

import random


class Casilla:
    """Representa una celda individual del tablero."""

    def __init__(self):
        self.mina = False
        self.revelada = False
        self.marcada = False  # bandera puesta por el jugador (sospecha de mina)
        self.numero = 0  # cantidad de minas adyacentes

    def __repr__(self):
        return (f"Casilla(mina={self.mina}, revelada={self.revelada}, "
                f"marcada={self.marcada}, numero={self.numero})")


class CoordenadaInvalidaError(Exception):
    """Se lanza cuando la coordenada (fila, columna) está fuera del tablero."""
    pass


class Juego:
    """
    Controla el estado y las reglas del Buscaminas.

    Estados posibles: "en curso", "ganado", "perdido".
    """

    ESTADO_EN_CURSO = "en curso"
    ESTADO_GANADO = "ganado"
    ESTADO_PERDIDO = "perdido"

    def __init__(self, filas=5, columnas=5, minas=3, semilla=None):
        if filas <= 0 or columnas <= 0:
            raise ValueError("Filas y columnas deben ser mayores a 0")
        if minas < 0 or minas >= filas * columnas:
            raise ValueError("La cantidad de minas debe ser menor al total de casillas")

        self.filas = filas
        self.columnas = columnas
        self.minas = minas
        self.estado = self.ESTADO_EN_CURSO
        self.jugadas_realizadas = 0
        self.banderas_colocadas = 0

        if semilla is not None:
            random.seed(semilla)

        self.tablero = [[Casilla() for _ in range(columnas)] for _ in range(filas)]
        self._colocar_minas()
        self._calcular_numeros()

    # ------------------------------------------------------------------
    # Inicialización del tablero
    # ------------------------------------------------------------------
    def _colocar_minas(self):
        """Coloca minas aleatoriamente sin repetir posición."""
        colocadas = 0
        while colocadas < self.minas:
            f = random.randint(0, self.filas - 1)
            c = random.randint(0, self.columnas - 1)
            if not self.tablero[f][c].mina:
                self.tablero[f][c].mina = True
                colocadas += 1

    def _vecinos(self, f, c):
        """Genera las coordenadas válidas adyacentes a (f, c), incluidas diagonales."""
        for i in range(f - 1, f + 2):
            for j in range(c - 1, c + 2):
                if (i, j) != (f, c) and 0 <= i < self.filas and 0 <= j < self.columnas:
                    yield i, j

    def _calcular_numeros(self):
        """Calcula, para cada casilla sin mina, cuántas minas la rodean."""
        for f in range(self.filas):
            for c in range(self.columnas):
                if self.tablero[f][c].mina:
                    continue
                contador = sum(
                    1 for (i, j) in self._vecinos(f, c) if self.tablero[i][j].mina
                )
                self.tablero[f][c].numero = contador

    # ------------------------------------------------------------------
    # Validaciones
    # ------------------------------------------------------------------
    def coordenada_valida(self, f, c):
        return 0 <= f < self.filas and 0 <= c < self.columnas

    def _validar_coordenada(self, f, c):
        if not self.coordenada_valida(f, c):
            raise CoordenadaInvalidaError(
                f"Coordenada ({f}, {c}) fuera de rango. "
                f"Filas: 0-{self.filas - 1}, Columnas: 0-{self.columnas - 1}"
            )

    # ------------------------------------------------------------------
    # Acciones del jugador
    # ------------------------------------------------------------------
    def realizar_jugada(self, f, c):
        """
        Revela la casilla (f, c).

        Devuelve uno de estos códigos de resultado:
          "INVALIDA"        -> coordenada fuera del tablero
          "YA_REVELADA"     -> la casilla ya estaba abierta
          "MARCADA"         -> la casilla tiene una bandera, no se puede abrir
          "PERDISTE"        -> se reveló una mina
          "GANASTE"         -> con esta jugada se completó el tablero
          "OK"              -> jugada válida, el juego continúa
        """
        if self.estado != self.ESTADO_EN_CURSO:
            return "JUEGO_TERMINADO"

        if not self.coordenada_valida(f, c):
            return "INVALIDA"

        casilla = self.tablero[f][c]

        if casilla.revelada:
            return "YA_REVELADA"

        if casilla.marcada:
            return "MARCADA"

        self.jugadas_realizadas += 1

        if casilla.mina:
            casilla.revelada = True
            self.estado = self.ESTADO_PERDIDO
            return "PERDISTE"

        # Revelado en cascada si la casilla tiene 0 minas vecinas
        self._revelar_en_cascada(f, c)

        if self._verificar_victoria():
            self.estado = self.ESTADO_GANADO
            return "GANASTE"

        return "OK"

    def _revelar_en_cascada(self, f, c):
        """
        Revela la casilla y, si su número es 0, expande automáticamente
        a las casillas vecinas (comportamiento estándar del Buscaminas).
        Implementado de forma iterativa para evitar límites de recursión
        en tableros grandes.
        """
        pila = [(f, c)]
        while pila:
            i, j = pila.pop()
            casilla = self.tablero[i][j]
            if casilla.revelada or casilla.marcada or casilla.mina:
                continue
            casilla.revelada = True
            if casilla.numero == 0:
                for vi, vj in self._vecinos(i, j):
                    vecino = self.tablero[vi][vj]
                    if not vecino.revelada and not vecino.mina and not vecino.marcada:
                        pila.append((vi, vj))

    def alternar_bandera(self, f, c):
        """
        Coloca o quita una bandera de sospecha de mina en (f, c).
        No se puede marcar una casilla ya revelada.
        Devuelve True si la operación fue válida, False si no.
        """
        if self.estado != self.ESTADO_EN_CURSO:
            return False
        if not self.coordenada_valida(f, c):
            return False

        casilla = self.tablero[f][c]
        if casilla.revelada:
            return False

        casilla.marcada = not casilla.marcada
        self.banderas_colocadas += 1 if casilla.marcada else -1
        return True

    def _verificar_victoria(self):
        """El jugador gana cuando todas las casillas sin mina están reveladas."""
        for fila in self.tablero:
            for casilla in fila:
                if not casilla.mina and not casilla.revelada:
                    return False
        return True

    # ------------------------------------------------------------------
    # Utilidades de consulta (útiles para la interfaz y para pruebas)
    # ------------------------------------------------------------------
    def minas_restantes_estimadas(self):
        """Minas totales menos banderas colocadas (puede ser negativo si el jugador se equivoca)."""
        return self.minas - self.banderas_colocadas

    def revelar_todo(self):
        """Revela todo el tablero (usado al finalizar la partida)."""
        for fila in self.tablero:
            for casilla in fila:
                casilla.revelada = True
