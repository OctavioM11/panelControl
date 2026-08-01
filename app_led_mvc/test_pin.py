import inspect
import sys
import time

if not hasattr(inspect, "getargspec"):
    inspect.getargspec = lambda func: inspect.getfullargspec(func)[:4]

from pyfirmata import Arduino, OUTPUT

port = sys.argv[1] if len(sys.argv) > 1 else "COM4"
pin_n = int(sys.argv[2]) if len(sys.argv) > 2 else 13

print(f"Conectando a {port} ...")
board = Arduino(port)
print("Conectado. Configurando pin como salida ...")

pin = board.get_pin(f"d:{pin_n}:o")
pin.mode = OUTPUT

print("Escribiendo 1 (encender) ...")
pin.write(1)
print(f"  valor del pin tras escribir 1: {pin.read()}")
time.sleep(2)

print("Escribiendo 0 (apagar) ...")
pin.write(0)
print(f"  valor del pin tras escribir 0: {pin.read()}")
time.sleep(2)

print("Escribiendo 1 (encender) ...")
pin.write(1)
time.sleep(1)

print("Finalizando ...")
board.exit()
print("Listo.")
