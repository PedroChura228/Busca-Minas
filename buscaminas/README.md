# Buscaminas (Minesweeper) — Python

**Semana 3: Integración, mejoras y pruebas completas**

Juego de Buscaminas completo, con lógica separada de la interfaz, dos
interfaces de usuario (gráfica con Tkinter y de consola), suite de pruebas
unitarias y evidencia del ciclo TDD aplicado durante el desarrollo.

---

## 📁 Estructura del proyecto

```
buscaminas/
├── src/
│   ├── modelo.py            # Lógica pura del juego (reglas, tablero, validaciones)
│   ├── interfaz_gui.py      # Interfaz gráfica con Tkinter
│   ├── interfaz_consola.py  # Interfaz de texto por consola
│   └── main.py              # Punto de entrada: elige GUI o consola
├── tests/
│   └── test_modelo.py       # Suite de 22 pruebas unitarias (unittest)
└── README.md
```

La separación entre `modelo.py` (lógica) y las interfaces (`interfaz_gui.py`,
`interfaz_consola.py`) es intencional: permite probar todas las reglas del
juego sin depender de ventanas ni de `input()`, y reutilizar la misma lógica
en cualquier interfaz futura (por ejemplo, una versión web).

---

## ⚙️ Requisitos

- **Python 3.8 o superior** (recomendado 3.10+).
- **Tkinter**: viene preinstalado con Python en Windows y macOS. 
- No se necesitan librerías externas ni `pip install` de nada — todo el
  proyecto usa solamente la librería estándar de Python.

---

## ▶️ Cómo ejecutar el juego en Visual Studio Code

### 1. Abrir el proyecto
1. Crea una carpeta (por ejemplo `buscaminas`) y coloca dentro las subcarpetas
   `src/` y `tests/` con sus respectivos archivos `.py` tal como se muestra
   en la estructura de arriba.
2. En VS Code: `Archivo → Abrir carpeta...` y selecciona la carpeta
   `buscaminas`.
3. Verifica que VS Code tenga seleccionado un intérprete de Python. Si no,
   presiona `Ctrl+Shift+P` → escribe `Python: Select Interpreter` → elige
   tu instalación de Python.

### 2. Ejecutar el juego (interfaz gráfica o consola)
Presiona el icono RUN estando en el main.py.

Esto te mostrará un menú para elegir entre:
- **1** → Interfaz gráfica (Tkinter) — ventana con cuadrícula clicable.
- **2** → Interfaz de consola — juego por texto, ingresando fila/columna.

> python interfaz_gui.py        # solo la interfaz gráfica
> python interfaz_consola.py    # solo la interfaz de consola

### 3. Controles de la interfaz gráfica
- **Clic izquierdo** sobre una celda → revela la casilla.
- **Clic derecho** sobre una celda → coloca o quita una bandera 🚩
  (para marcar casillas que sospechas tienen mina).
- Botón **⚙ Configurar** (arriba a la derecha) → cambia filas, columnas
  y cantidad de minas, y empieza una partida nueva.
- Botón de la carita 🙂 (centro superior) → reinicia la partida actual
  con la misma configuración.
- El contador 💣 muestra minas restantes estimadas; el contador ⏱ muestra
  el tiempo transcurrido.

### 4. Controles de la interfaz de consola
Al iniciar, te pedirá filas, columnas y cantidad de minas (Enter para
usar los valores por defecto 5×5 con 3 minas). Luego, en cada turno:
- Escribe `r` para revelar una casilla, `b` para poner/quitar bandera,
  o `s` para salir.
- Ingresa la fila y columna (números, empezando desde 0).

---

## 🧪 Cómo ejecutar las pruebas (suite de tests)

Desde la carpeta raíz del proyecto (`buscaminas/`, la que contiene `src/` y
`tests/`), ejecuta en la terminal de VS Code:

```bash
python -m unittest discover -s tests -v
```

Esto ejecuta las **22 pruebas unitarias** que cubren:

| Categoría                          | Qué verifica |
|------------------------------------|--------------|
| Construcción del tablero           | Dimensiones correctas, cantidad exacta de minas colocadas, estado inicial, rechazo de parámetros inválidos (filas/columnas ≤ 0, minas ≥ total de casillas) |
| Cálculo de números                 | Que el número mostrado en cada casilla coincida exactamente con la cantidad real de minas vecinas |
| Jugadas                            | Coordenadas fuera de rango, revelar una mina (derrota), revelar casilla ya abierta, no permitir jugar después de terminado el juego, no poder revelar una casilla marcada con bandera |
| Revelado en cascada                | Que una casilla con número 0 expanda automáticamente a sus vecinas |
| Condición de victoria              | Revelar todas las casillas sin mina termina el juego como "ganado"; caso límite con 0 minas |
| Banderas                           | Marcar/desmarcar, no poder marcar una casilla ya revelada, conteo de minas restantes estimadas |
| Utilidades                         | `revelar_todo()` deja todo el tablero visible (usado al finalizar la partida) |

Resultado esperado al ejecutar:

```
Ran 22 tests in 0.005s

OK
```

---

## 🔁 Evidencia del ciclo TDD aplicado

El desarrollo de `modelo.py` siguió el ciclo **Red → Green → Refactor**:

1. **Red (prueba que falla primero):** Antes de escribir cada función de
   reglas (por ejemplo, el revelado en cascada o el sistema de banderas),
   se escribió primero la prueba correspondiente en `test_modelo.py`
   describiendo el comportamiento esperado
   (ej. `test_casilla_con_numero_cero_revela_vecinos_automaticamente`).
   Al ejecutarse contra el código base original (el que no tenía banderas
   ni cascada), esa prueba fallaba porque el método no existía o el
   comportamiento no estaba implementado.

2. **Green (hacer pasar la prueba):** Se implementó el método mínimo
   necesario en `Juego` (por ejemplo `_revelar_en_cascada`,
   `alternar_bandera`) hasta que la prueba pasara.

3. **Refactor:** Una vez en verde, se refactorizó el código original
   (`Casilla`/`Juego` del script inicial) para:
   - Separar la lógica en su propio módulo (`modelo.py`), sin mezclarla
     con `print`/`input`.
   - Cambiar los resultados de texto libre (`"Error"`, `"Perdiste"`, `"OK"`)
     por **códigos de resultado explícitos y consistentes**
     (`"INVALIDA"`, `"YA_REVELADA"`, `"MARCADA"`, `"PERDISTE"`, `"GANASTE"`,
     `"OK"`, `"JUEGO_TERMINADO"`), facilitando que tanto la consola como la
     GUI reaccionen de forma clara a cada caso.
   - Extraer el cálculo de vecinos a un método reutilizable `_vecinos(f, c)`
     usado tanto por `_calcular_numeros` como por `_revelar_en_cascada`,
     eliminando duplicación del doble `for` anidado.
   - Agregar validaciones de construcción (`ValueError` si filas/columnas/minas
     son inválidas) que no existían en el código base.

   Tras cada refactor se volvió a correr `python -m unittest discover -s tests`
   para confirmar que las 22 pruebas seguían en verde (sin regresiones).

Este ciclo se repitió para cada nueva regla agregada (banderas, cascada,
validación de parámetros, estado "juego terminado"), garantizando que el
comportamiento final del juego esté respaldado por pruebas automatizadas
desde su concepción y no añadido "a ciegas" después de escribir la interfaz.

---

## ✅ Validaciones finales incluidas

- No se puede jugar en coordenadas fuera del tablero.
- No se puede revelar una casilla ya revelada.
- No se puede revelar una casilla marcada con bandera (hay que quitarla primero).
- No se puede seguir jugando una vez que el juego terminó (ganado o perdido).
- No se puede construir un tablero con filas/columnas ≤ 0.
- No se puede construir un tablero donde la cantidad de minas sea igual o
  mayor a la cantidad total de casillas.
- Las entradas no numéricas en la interfaz de consola se manejan sin que
  el programa se caiga (`try/except ValueError`).
- Si Tkinter no está disponible en el sistema, `main.py` cae automáticamente
  a la interfaz de consola en lugar de fallar.

---

