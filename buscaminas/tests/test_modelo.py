"""
test_modelo.py
---------------
Suite de pruebas unitarias para la lógica del Buscaminas (modelo.py).

Para ejecutar (desde la carpeta raíz del proyecto 'buscaminas'):
    python -m unittest discover -s tests -v

Estas pruebas cubren:
  - Creación e inicialización del tablero
  - Colocación correcta de minas
  - Cálculo de números (minas vecinas)
  - Jugadas válidas e inválidas
  - Revelado en cascada (casillas con número 0)
  - Condición de victoria
  - Condición de derrota
  - Sistema de banderas (marcar/desmarcar)
  - Validación de parámetros de construcción del juego
"""

import sys
import os
import unittest

# Permite importar 'modelo' sin instalar el proyecto como paquete
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from modelo import Juego, Casilla, CoordenadaInvalidaError


class TestCasilla(unittest.TestCase):

    def test_casilla_inicial_sin_mina_ni_revelar(self):
        c = Casilla()
        self.assertFalse(c.mina)
        self.assertFalse(c.revelada)
        self.assertFalse(c.marcada)
        self.assertEqual(c.numero, 0)


class TestConstruccionJuego(unittest.TestCase):

    def test_tablero_tiene_dimensiones_correctas(self):
        juego = Juego(filas=5, columnas=4, minas=3, semilla=1)
        self.assertEqual(len(juego.tablero), 5)
        self.assertEqual(len(juego.tablero[0]), 4)

    def test_cantidad_de_minas_colocadas_es_correcta(self):
        juego = Juego(filas=6, columnas=6, minas=7, semilla=42)
        total_minas = sum(
            1 for fila in juego.tablero for casilla in fila if casilla.mina
        )
        self.assertEqual(total_minas, 7)

    def test_estado_inicial_en_curso(self):
        juego = Juego(semilla=1)
        self.assertEqual(juego.estado, Juego.ESTADO_EN_CURSO)

    def test_rechaza_filas_o_columnas_invalidas(self):
        with self.assertRaises(ValueError):
            Juego(filas=0, columnas=5, minas=1)
        with self.assertRaises(ValueError):
            Juego(filas=5, columnas=-1, minas=1)

    def test_rechaza_minas_iguales_o_mayores_al_total_de_casillas(self):
        with self.assertRaises(ValueError):
            Juego(filas=2, columnas=2, minas=4)  # 4 casillas, 4 minas -> inválido
        with self.assertRaises(ValueError):
            Juego(filas=2, columnas=2, minas=10)

    def test_acepta_cero_minas(self):
        # Un tablero sin minas es válido (caso límite) y se gana con la primera jugada útil
        juego = Juego(filas=2, columnas=2, minas=0, semilla=1)
        self.assertEqual(juego.minas, 0)


class TestCalculoNumeros(unittest.TestCase):

    def test_casilla_con_mina_no_tiene_numero_calculado(self):
        # Forzamos un tablero controlado manualmente para verificar el cálculo
        juego = Juego(filas=3, columnas=3, minas=1, semilla=1)
        # Encontramos la mina y verificamos que su 'numero' siga en 0 (no se calcula)
        for fila in juego.tablero:
            for casilla in fila:
                if casilla.mina:
                    self.assertEqual(casilla.numero, 0)

    def test_suma_de_numeros_es_coherente_con_minas_vecinas(self):
        juego = Juego(filas=4, columnas=4, minas=5, semilla=7)
        for f in range(juego.filas):
            for c in range(juego.columnas):
                casilla = juego.tablero[f][c]
                if casilla.mina:
                    continue
                contador_manual = 0
                for i in range(f - 1, f + 2):
                    for j in range(c - 1, c + 2):
                        if (i, j) != (f, c) and 0 <= i < juego.filas and 0 <= j < juego.columnas:
                            if juego.tablero[i][j].mina:
                                contador_manual += 1
                self.assertEqual(casilla.numero, contador_manual)


class TestJugadas(unittest.TestCase):

    def setUp(self):
        # Semilla fija para resultados reproducibles en cada prueba
        self.juego = Juego(filas=5, columnas=5, minas=3, semilla=123)

    def test_jugada_fuera_de_rango_es_invalida(self):
        self.assertEqual(self.juego.realizar_jugada(-1, 0), "INVALIDA")
        self.assertEqual(self.juego.realizar_jugada(0, 100), "INVALIDA")
        self.assertEqual(self.juego.realizar_jugada(100, 100), "INVALIDA")

    def test_revelar_casilla_sin_mina_devuelve_ok_o_ganaste(self):
        # Buscamos una casilla sin mina para probar
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                if not self.juego.tablero[f][c].mina:
                    resultado = self.juego.realizar_jugada(f, c)
                    self.assertIn(resultado, ("OK", "GANASTE"))
                    self.assertTrue(self.juego.tablero[f][c].revelada)
                    return
        self.fail("No se encontró ninguna casilla sin mina (no debería pasar)")

    def test_revelar_mina_termina_el_juego_como_perdido(self):
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                if self.juego.tablero[f][c].mina:
                    resultado = self.juego.realizar_jugada(f, c)
                    self.assertEqual(resultado, "PERDISTE")
                    self.assertEqual(self.juego.estado, Juego.ESTADO_PERDIDO)
                    return
        self.fail("No se encontró ninguna mina (no debería pasar)")

    def test_revelar_casilla_ya_revelada_devuelve_codigo_especifico(self):
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                if not self.juego.tablero[f][c].mina:
                    self.juego.realizar_jugada(f, c)
                    resultado_repetido = self.juego.realizar_jugada(f, c)
                    self.assertEqual(resultado_repetido, "YA_REVELADA")
                    return

    def test_no_se_puede_jugar_despues_de_terminado_el_juego(self):
        # Forzamos una derrota
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                if self.juego.tablero[f][c].mina:
                    self.juego.realizar_jugada(f, c)
                    break
            else:
                continue
            break

        self.assertEqual(self.juego.estado, Juego.ESTADO_PERDIDO)
        resultado = self.juego.realizar_jugada(0, 0)
        self.assertEqual(resultado, "JUEGO_TERMINADO")

    def test_no_se_puede_revelar_casilla_marcada_con_bandera(self):
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                if not self.juego.tablero[f][c].mina:
                    self.juego.alternar_bandera(f, c)
                    resultado = self.juego.realizar_jugada(f, c)
                    self.assertEqual(resultado, "MARCADA")
                    return


class TestVictoria(unittest.TestCase):

    def test_revelar_todas_las_casillas_sin_mina_gana_el_juego(self):
        juego = Juego(filas=3, columnas=3, minas=1, semilla=5)
        for f in range(juego.filas):
            for c in range(juego.columnas):
                if not juego.tablero[f][c].mina and not juego.tablero[f][c].revelada:
                    juego.realizar_jugada(f, c)

        self.assertEqual(juego.estado, Juego.ESTADO_GANADO)

    def test_juego_sin_minas_se_gana_con_una_sola_jugada_por_cascada(self):
        # Con 0 minas, la primera jugada debería revelar todo el tablero en cascada
        juego = Juego(filas=3, columnas=3, minas=0, semilla=1)
        resultado = juego.realizar_jugada(0, 0)
        self.assertEqual(resultado, "GANASTE")
        self.assertEqual(juego.estado, Juego.ESTADO_GANADO)


class TestRevelarEnCascada(unittest.TestCase):

    def test_casilla_con_numero_cero_revela_vecinos_automaticamente(self):
        # Tablero grande con pocas minas: alta probabilidad de zonas en 0
        juego = Juego(filas=8, columnas=8, minas=2, semilla=99)

        # Buscamos una casilla con número 0
        objetivo = None
        for f in range(juego.filas):
            for c in range(juego.columnas):
                casilla = juego.tablero[f][c]
                if not casilla.mina and casilla.numero == 0:
                    objetivo = (f, c)
                    break
            if objetivo:
                break

        self.assertIsNotNone(objetivo, "No se encontró casilla con número 0 con esta semilla")
        f, c = objetivo
        juego.realizar_jugada(f, c)

        # Al menos un vecino directo debería haberse revelado también
        vecinos_revelados = any(
            juego.tablero[i][j].revelada for i, j in juego._vecinos(f, c)
        )
        self.assertTrue(vecinos_revelados)


class TestBanderas(unittest.TestCase):

    def setUp(self):
        self.juego = Juego(filas=4, columnas=4, minas=2, semilla=10)

    def test_alternar_bandera_marca_y_desmarca(self):
        resultado_1 = self.juego.alternar_bandera(0, 0)
        self.assertTrue(resultado_1)
        self.assertTrue(self.juego.tablero[0][0].marcada)

        resultado_2 = self.juego.alternar_bandera(0, 0)
        self.assertTrue(resultado_2)
        self.assertFalse(self.juego.tablero[0][0].marcada)

    def test_no_se_puede_marcar_casilla_revelada(self):
        # Revelamos una casilla sin mina primero
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                if not self.juego.tablero[f][c].mina:
                    self.juego.realizar_jugada(f, c)
                    resultado = self.juego.alternar_bandera(f, c)
                    self.assertFalse(resultado)
                    return

    def test_minas_restantes_estimadas_disminuye_al_marcar(self):
        antes = self.juego.minas_restantes_estimadas()
        self.juego.alternar_bandera(0, 0)
        despues = self.juego.minas_restantes_estimadas()
        self.assertEqual(despues, antes - 1)


class TestRevelarTodo(unittest.TestCase):

    def test_revelar_todo_deja_todas_las_casillas_reveladas(self):
        juego = Juego(filas=4, columnas=4, minas=3, semilla=2)
        juego.revelar_todo()
        for fila in juego.tablero:
            for casilla in fila:
                self.assertTrue(casilla.revelada)


if __name__ == "__main__":
    unittest.main(verbosity=2)
