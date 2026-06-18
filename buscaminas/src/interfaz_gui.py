"""
interfaz_gui.py
-----------------
Interfaz gráfica (Tkinter) para el Buscaminas.

Usa exclusivamente la lógica de 'modelo.py'; este archivo solo se encarga
de la presentación visual y de traducir clics del mouse en llamadas al modelo.

Ejecutar con:
    python src/interfaz_gui.py

Requisitos: solo la librería estándar de Python (tkinter ya viene incluida
en las instalaciones normales de Python para Windows/Mac/Linux).
"""

import tkinter as tk
from tkinter import messagebox, simpledialog

from modelo import Juego


# ----------------------------------------------------------------------
# Paleta de colores y estilos
# ----------------------------------------------------------------------
COLOR_FONDO = "#1e2230"
COLOR_PANEL = "#262b3d"
COLOR_OCULTA = "#3a4060"
COLOR_OCULTA_HOVER = "#4a5180"
COLOR_REVELADA = "#e9ecf5"
COLOR_MINA = "#e74c3c"
COLOR_BANDERA_BG = "#f1c40f"
COLOR_TEXTO_CLARO = "#f5f6fa"
COLOR_TEXTO_ACENTO = "#7fd1ae"

COLORES_NUMERO = {
    1: "#2d6cdf",
    2: "#2e9e44",
    3: "#d6442d",
    4: "#5b2d96",
    5: "#a3531a",
    6: "#1f9c97",
    7: "#1c1c1c",
    8: "#6e6e6e",
}

TAMANO_CELDA = 36


class BuscaminasGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Buscaminas")
        self.root.configure(bg=COLOR_FONDO)
        self.root.resizable(False, False)

        self.filas, self.columnas, self.minas = 8, 8, 10
        self.juego = None
        self.botones = []
        self.cronometro_id = None
        self.segundos_transcurridos = 0
        self.partida_iniciada = False

        self._construir_panel_superior()
        self._construir_tablero_frame()
        self.nueva_partida()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def _construir_panel_superior(self):
        panel = tk.Frame(self.root, bg=COLOR_PANEL, padx=12, pady=10)
        panel.pack(fill="x")

        self.label_minas = tk.Label(
            panel, text="💣 0", font=("Segoe UI", 13, "bold"),
            bg=COLOR_PANEL, fg=COLOR_TEXTO_CLARO
        )
        self.label_minas.pack(side="left")

        self.boton_reiniciar = tk.Button(
            panel, text="🙂", font=("Segoe UI", 14),
            command=self.nueva_partida, relief="flat",
            bg=COLOR_OCULTA, fg=COLOR_TEXTO_CLARO,
            activebackground=COLOR_OCULTA_HOVER, width=3, cursor="hand2"
        )
        self.boton_reiniciar.pack(side="left", expand=True, padx=10)

        self.label_tiempo = tk.Label(
            panel, text="⏱ 0", font=("Segoe UI", 13, "bold"),
            bg=COLOR_PANEL, fg=COLOR_TEXTO_CLARO
        )
        self.label_tiempo.pack(side="left")

        self.boton_config = tk.Button(
            panel, text="⚙ Configurar", font=("Segoe UI", 10),
            command=self.abrir_configuracion, relief="flat",
            bg=COLOR_OCULTA, fg=COLOR_TEXTO_CLARO,
            activebackground=COLOR_OCULTA_HOVER, cursor="hand2"
        )
        self.boton_config.pack(side="right")

        self.label_estado = tk.Label(
            self.root, text="Haz clic izquierdo para revelar · clic derecho para marcar",
            font=("Segoe UI", 9), bg=COLOR_FONDO, fg=COLOR_TEXTO_ACENTO
        )
        self.label_estado.pack(pady=(8, 0))

    def _construir_tablero_frame(self):
        self.frame_tablero = tk.Frame(self.root, bg=COLOR_FONDO, padx=12, pady=12)
        self.frame_tablero.pack()

    # ------------------------------------------------------------------
    # Configuración de partida
    # ------------------------------------------------------------------
    def abrir_configuracion(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Configurar partida")
        ventana.configure(bg=COLOR_PANEL, padx=20, pady=20)
        ventana.resizable(False, False)
        ventana.grab_set()

        campos = {}

        def fila_entrada(texto, valor_inicial, fila_idx):
            tk.Label(ventana, text=texto, bg=COLOR_PANEL, fg=COLOR_TEXTO_CLARO,
                     font=("Segoe UI", 10)).grid(row=fila_idx, column=0, sticky="w", pady=4)
            entrada = tk.Entry(ventana, width=8)
            entrada.insert(0, str(valor_inicial))
            entrada.grid(row=fila_idx, column=1, pady=4, padx=(10, 0))
            return entrada

        campos["filas"] = fila_entrada("Filas:", self.filas, 0)
        campos["columnas"] = fila_entrada("Columnas:", self.columnas, 1)
        campos["minas"] = fila_entrada("Minas:", self.minas, 2)

        def confirmar():
            try:
                f = int(campos["filas"].get())
                c = int(campos["columnas"].get())
                m = int(campos["minas"].get())
                if f <= 0 or c <= 0:
                    raise ValueError("Filas y columnas deben ser positivas")
                if m < 0 or m >= f * c:
                    raise ValueError("La cantidad de minas no es válida para ese tablero")
            except ValueError as error:
                messagebox.showerror("Datos inválidos", str(error))
                return

            self.filas, self.columnas, self.minas = f, c, m
            ventana.destroy()
            self.nueva_partida()

        tk.Button(
            ventana, text="Iniciar nueva partida", command=confirmar,
            bg=COLOR_TEXTO_ACENTO, fg="#0c1a14", font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2"
        ).grid(row=3, column=0, columnspan=2, pady=(14, 0), sticky="ew")

    # ------------------------------------------------------------------
    # Ciclo de partida
    # ------------------------------------------------------------------
    def nueva_partida(self):
        if self.cronometro_id is not None:
            self.root.after_cancel(self.cronometro_id)
            self.cronometro_id = None

        self.juego = Juego(filas=self.filas, columnas=self.columnas, minas=self.minas)
        self.segundos_transcurridos = 0
        self.partida_iniciada = False
        self.boton_reiniciar.configure(text="🙂")
        self.label_tiempo.configure(text="⏱ 0")
        self._actualizar_contador_minas()
        self.label_estado.configure(
            text="Haz clic izquierdo para revelar · clic derecho para marcar",
            fg=COLOR_TEXTO_ACENTO
        )
        self._dibujar_tablero()

    def _dibujar_tablero(self):
        for widget in self.frame_tablero.winfo_children():
            widget.destroy()

        self.botones = [
            [None for _ in range(self.juego.columnas)] for _ in range(self.juego.filas)
        ]

        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                boton = tk.Button(
                    self.frame_tablero,
                    width=2, height=1,
                    font=("Segoe UI", 11, "bold"),
                    bg=COLOR_OCULTA, activebackground=COLOR_OCULTA_HOVER,
                    relief="flat", bd=0, cursor="hand2",
                )
                boton.grid(row=f, column=c, padx=1, pady=1)
                boton.bind("<Button-1>", lambda e, f=f, c=c: self.click_izquierdo(f, c))
                boton.bind("<Button-3>", lambda e, f=f, c=c: self.click_derecho(f, c))
                self.botones[f][c] = boton

    def _iniciar_cronometro_si_corresponde(self):
        if not self.partida_iniciada:
            self.partida_iniciada = True
            self._tick_cronometro()

    def _tick_cronometro(self):
        if self.juego.estado != Juego.ESTADO_EN_CURSO:
            return
        self.segundos_transcurridos += 1
        self.label_tiempo.configure(text=f"⏱ {self.segundos_transcurridos}")
        self.cronometro_id = self.root.after(1000, self._tick_cronometro)

    def _actualizar_contador_minas(self):
        self.label_minas.configure(text=f"💣 {self.juego.minas_restantes_estimadas()}")

    # ------------------------------------------------------------------
    # Manejo de clics
    # ------------------------------------------------------------------
    def click_izquierdo(self, f, c):
        if self.juego.estado != Juego.ESTADO_EN_CURSO:
            return

        self._iniciar_cronometro_si_corresponde()
        resultado = self.juego.realizar_jugada(f, c)

        if resultado in ("INVALIDA", "YA_REVELADA", "MARCADA", "JUEGO_TERMINADO"):
            self._refrescar_tablero()
            return

        if resultado == "PERDISTE":
            self.juego.revelar_todo()
            self._refrescar_tablero()
            self.boton_reiniciar.configure(text="😵")
            self.label_estado.configure(text="💥 ¡Pisaste una mina! Perdiste.", fg=COLOR_MINA)
            self._detener_cronometro()
            return

        if resultado == "GANASTE":
            self.juego.revelar_todo()
            self._refrescar_tablero()
            self.boton_reiniciar.configure(text="😎")
            self.label_estado.configure(text="🎉 ¡Ganaste! Campo despejado.", fg=COLOR_TEXTO_ACENTO)
            self._detener_cronometro()
            return

        self._refrescar_tablero()

    def click_derecho(self, f, c):
        if self.juego.estado != Juego.ESTADO_EN_CURSO:
            return
        self._iniciar_cronometro_si_corresponde()
        self.juego.alternar_bandera(f, c)
        self._actualizar_contador_minas()
        self._refrescar_tablero()

    def _detener_cronometro(self):
        if self.cronometro_id is not None:
            self.root.after_cancel(self.cronometro_id)
            self.cronometro_id = None

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    def _refrescar_tablero(self):
        for f in range(self.juego.filas):
            for c in range(self.juego.columnas):
                casilla = self.juego.tablero[f][c]
                boton = self.botones[f][c]

                if casilla.marcada and not casilla.revelada:
                    boton.configure(text="🚩", bg=COLOR_BANDERA_BG, fg="#0c1a14",
                                     state="normal", relief="flat")
                elif not casilla.revelada:
                    boton.configure(text="", bg=COLOR_OCULTA, state="normal", relief="flat")
                elif casilla.mina:
                    boton.configure(text="💣", bg=COLOR_MINA, fg="white",
                                     state="disabled", relief="flat",
                                     disabledforeground="white")
                else:
                    numero = casilla.numero
                    texto = str(numero) if numero > 0 else ""
                    color_texto = COLORES_NUMERO.get(numero, COLOR_TEXTO_CLARO)
                    boton.configure(
                        text=texto, bg=COLOR_REVELADA, fg=color_texto,
                        state="disabled", relief="flat",
                        disabledforeground=color_texto
                    )


def main():
    root = tk.Tk()
    BuscaminasGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
