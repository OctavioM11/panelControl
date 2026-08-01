# App LED con PyQt5 - Arquitectura MVC

Programa generado a partir del refactor de `control_led.py`. Su objetivo es separar el **frontend** (diseño e interfaz) del **backend** (lógica de comunicación con el Arduino), siguiendo el patrón **MVC** (Modelo-Vista-Controlador).

## Arbol de directorios

```
app_led_mvc/
├── main.py                 # Punto de entrada + Controlador
├── backend/                # Capa backend (modelo) - no conoce la interfaz
│   ├── __init__.py         # Marca la carpeta como paquete Python
│   └── led_board.py        # Comunicacion con Arduino via Firmata (QThread)
└── view/                   # Capa frontend (vista) - no conoce el Arduino
    ├── __init__.py         # Marca la carpeta como paquete Python
    └── led_window.py       # Ventana PyQt5 con los widgets y los estilos (QSS)
```

## Explicacion de cada archivo

### `main.py` - Controlador y punto de entrada
- Ejecuta la aplicacion: crea `QApplication`, aplica los estilos y muestra la ventana.
- Define la clase `LedController`, el **controlador** que actua de intermediario:
  - Escucha las señales de la vista (`connect_requested`, `toggle_requested`, `refresh_requested`, `closed`).
  - Llama a los metodos del backend (`LedBoard.connect`, `toggle`, `disconnect`).
  - Actualiza la vista con los resultados (`set_status`, `set_led_on`, `set_connecting`, etc.).
- Es la unica capa que conoce a la vista Y al backend, por eso conecta ambas.
- El flujo de comunicacion es: `Vista --señal--> Controlador --metodo--> Backend`, y al regreso `Backend --señal--> Controlador --metodo--> Vista`.

### `backend/led_board.py` - Modelo / Backend
- Funciona como el **modelo**: contiene toda la logica de negocio y hardware.
- `list_serial_ports()`: devuelve los puertos COM disponibles usando `serial.tools.list_ports`.
- `BoardWorker(QThread)`: hilo secundario que abre la conexion `Arduino(port)` y obtiene el pin del LED, para no congelar la interfaz mientras conecta.
- `LedBoard(QObject)`: API de alto nivel del dispositivo. Expone:
  - Metodos: `connect(port, pin)`, `disconnect()`, `toggle()`.
  - Señales: `connected(str)`, `connect_failed(str)`, `state_changed(bool)`.
  - Propiedades: `is_on`, `is_busy`.
- `LedWriteError(Exception)`: excepcion propia para errores de escritura al Arduino.
- **No importa ni usa ningun widget** de PyQt5, solo `QObject`/`QThread` para señales y hilos.

### `view/led_window.py` - Vista / Frontend
- Contiene **toda la interfaz** y el **diseño** (`STYLE` en QSS, mismo tema oscuro del original).
- `LedWindow(QWidget)`: construye los widgets (título, estado, indicador LED, combos de puerto/pin y botones).
- Emite señales de intencion del usuario, sin saber que hay un Arduino detras:
  - `connect_requested(str, int)`: usuario pidio conectar.
  - `refresh_requested()`: usuario pidio actualizar puertos.
  - `toggle_requested()`: usuario pidio encender/apagar el LED.
  - `closed()`: la ventana se cerro.
- Expone metodos publicos que el controlador usa para reflejar el estado (`set_ports`, `set_status`, `set_led_on`, `set_connecting`, `set_led_enabled`).
- **No importa ni usa Firmata/serial**; desconoce por completo el hardware.

### `backend/__init__.py` y `view/__init__.py`
- Archivos vacios que convierten a `backend` y `view` en **paquetes Python**, permitiendo imports como `from backend.led_board import LedBoard` y `from view.led_window import LedWindow`.

## Como se ejecuta

```bash
python main.py
```

## Como se genero (refactor de control_led.py)

El archivo original `control_led.py` combinaba en una sola clase `ControlLed` tres responsabilidades: los widgets + estilos, la comunicacion Firmata y la logica de conexion. El refactor las separo:

| Responsabilidad | Antes | Ahora |
| --------------- | ----- | ----- |
| Diseño y widgets | `STYLE` + widgets en `ControlLed` | `view/led_window.py` |
| Comunicacion con Arduino | `BoardWorker` dentro de `control_led.py` | `backend/led_board.py` |
| Logica que conecta ambos | metodos dentro de `ControlLed` | `LedController` en `main.py` |

El comportamiento y el diseño visual quedaron identicos; solo cambio la organizacion.
