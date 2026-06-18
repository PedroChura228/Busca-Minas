"""
main.py
--------
Punto de entrada del proyecto Buscaminas.

Ejecutar con:
    python src/main.py

Permite elegir entre la interfaz gráfica (Tkinter) y la interfaz de consola.
"""

import sys


def main():
    print("=" * 40)
    print("        💣  BUSCAMINAS  💣")
    print("=" * 40)
    print("Elige cómo quieres jugar:")
    print("  1. Interfaz gráfica (Tkinter)  [recomendado]")
    print("  2. Interfaz de consola (texto)")
    opcion = input("Opción [1]: ").strip()

    if opcion == "2":
        from interfaz_consola import jugar
        jugar()
    else:
        try:
            from interfaz_gui import main as iniciar_gui
            iniciar_gui()
        except ImportError as error:
            print(f"\n⚠️  No se pudo cargar la interfaz gráfica ({error}).")
            print("Esto puede pasar si tkinter no está instalado en tu sistema.")
            print("Iniciando la interfaz de consola en su lugar...\n")
            from interfaz_consola import jugar
            jugar()


if __name__ == "__main__":
    sys.exit(main() or 0)
