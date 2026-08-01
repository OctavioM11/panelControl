import time

from pyfirmata import OUTPUT, Arduino


def main():
    port = "COM3"
    board = Arduino(port)
    print(f"Conexion establecida en {port}")

    led_pin = board.get_pin("d:13:o")
    led_pin.write(1)
    print("LED encendido")

    time.sleep(5)

    led_pin.write(0)
    print("LED apagado")

    board.exit()


if __name__ == "__main__":
    main()
