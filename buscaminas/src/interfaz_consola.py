"""
interfaz_consola.py
--------------------
Interfaz de texto (consola) para el Buscaminas.
Usa exclusivamente la lógica de 'modelo.py'; no duplica reglas del juego aquí.

Ejecutar con:
    python src/interfaz_consola.py
"""

from modelo import Juego, CoordenadaInvalidaError


SIMBOLO_MINA = "💣"
SIMBOLO_BANDERA = "🚩"
SIMBOLO_OCULTA = "■"


def mostrar_tablero(juego: Juego, revelar_todo: bool = False):
    print("\n    " + "  ".join(str(i).rjust(2) for i in range(juego.columnas)))
    print("   " + "----" * juego.columnas)
    for i, fila in enumerate(juego.tablero):
        linea = f"{str(i).rjust(2)} |"
        for casilla in fila:
            if revelar_todo and casilla.mina:
                linea += f" {SIMBOLO_MINA} "
            elif casilla.marcada and not casilla.revelada:
                linea += f" {SIMBOLO_BANDERA} "
            elif not casilla.revelada:
                linea += f" {SIMBOLO_OCULTA} "
            elif casilla.mina:
                linea += f" {SIMBOLO_MINA} "
            elif casilla.numero == 0:
                linea += "  · "
            else:
                linea += f"  {casilla.numero} "
        print(linea)
    print()


def pedir_dimensiones():
    print("=== Configuración de la partida ===")
    print("Presiona ENTER para usar los valores por defecto (5x5, 3 minas).")
    try:
        entrada_filas = input("Filas [5]: ").strip()
        entrada_columnas = input("Columnas [5]: ").strip()
        entrada_minas = input("Minas [3]: ").strip()

        filas = int(entrada_filas) if entrada_filas else 5
        columnas = int(entrada_columnas) if entrada_columnas else 5
        minas = int(entrada_minas) if entrada_minas else 3
        return filas, columnas, minas
    except ValueError:
        print("Entrada no válida, se usarán los valores por defecto (5x5, 3 minas).\n")
        return 5, 5, 3


def pedir_accion():
    print("Acciones: [r] revelar casilla   [b] poner/quitar bandera   [s] salir")
    accion = input("Acción [r]: ").strip().lower()
    return accion if accion in ("r", "b", "s") else "r"


def jugar():
    print("=" * 40)
    print("       💣  BUSCAMINAS - Consola  💣")
    print("=" * 40)

    while True:
        filas, columnas, minas = pedir_dimensiones()
        try:
            juego = Juego(filas=filas, columnas=columnas, minas=minas)
            break
        except ValueError as error:
            print(f"Error de configuración: {error}\n")

    while juego.estado == Juego.ESTADO_EN_CURSO:
        mostrar_tablero(juego)
        print(f"Minas restantes (estimadas): {juego.minas_restantes_estimadas()}")

        accion = pedir_accion()
        if accion == "s":
            print("Saliste de la partida. ¡Hasta la próxima!")
            return

        try:
            f = int(input("Fila: "))
            c = int(input("Columna: "))
        except ValueError:
            print("⚠️  Por favor, ingresa números válidos.\n")
            continue

        if accion == "b":
            ok = juego.alternar_bandera(f, c)
            if not ok:
                print("⚠️  No se pudo colocar/quitar la bandera en esa casilla.\n")
            continue

        try:
            resultado = juego.realizar_jugada(f, c)
        except Exception as error:
            print(f"⚠️  Error inesperado: {error}\n")
            continue

        if resultado == "INVALIDA":
            print("⚠️  Coordenada fuera del tablero.\n")
        elif resultado == "YA_REVELADA":
            print("⚠️  Esa casilla ya estaba revelada.\n")
        elif resultado == "MARCADA":
            print("⚠️  Esa casilla tiene una bandera; quítala antes de revelarla.\n")
        elif resultado == "PERDISTE":
            print("\n💥 ¡BOOM! Pisaste una mina.\n")
        elif resultado == "GANASTE":
            print("\n🎉 ¡Felicidades, despejaste todo el campo minado!\n")

    mostrar_tablero(juego, revelar_todo=True)
    if juego.estado == Juego.ESTADO_GANADO:
        print("Resultado final: ¡GANASTE! 🏆")
    else:
        print("Resultado final: PERDISTE 💥")


if __name__ == "__main__":
    jugar()
