import sys

from PyQt5.QtWidgets import QApplication, QMessageBox

from backend.led_board import LedBoard, LedWriteError, list_serial_ports
from view.led_window import STYLE, LedWindow


class LedController:
    def __init__(self):
        self.board = LedBoard()
        self.view = LedWindow()

        self.board.connected.connect(self.on_connected)
        self.board.connect_failed.connect(self.on_connect_failed)
        self.board.state_changed.connect(self.on_state_changed)

        self.view.refresh_requested.connect(self.refresh_ports)
        self.view.connect_requested.connect(self.connect_board)
        self.view.toggle_requested.connect(self.toggle_led)
        self.view.closed.connect(self.board.disconnect)

        self.refresh_ports()

    def refresh_ports(self):
        self.view.set_ports(list_serial_ports())

    def connect_board(self, port, pin):
        if not port:
            QMessageBox.warning(self.view, "Error", "No hay puertos COM disponibles.")
            return
        if self.board.is_busy:
            return
        self.view.set_connecting(True)
        self.view.set_status("Estado: Conectando...")
        self.board.connect(port, pin)

    def on_connected(self, port):
        self.view.set_connecting(False)
        self.view.set_led_enabled(True)
        self.view.set_status(
            f"Estado: Conectado a {port} (pin {self.view.current_pin()})"
        )

    def on_connect_failed(self, message):
        self.view.set_connecting(False)
        self.view.set_led_enabled(False)
        self.view.set_status("Estado: Sin conexion")
        QMessageBox.critical(self.view, "Error de conexion", message)

    def on_state_changed(self, on):
        self.view.set_led_on(on)
        state = "encendido" if on else "apagado"
        self.view.set_status(f"Estado: LED {state} ({self.view.current_port()})")

    def toggle_led(self):
        try:
            self.board.toggle()
        except LedWriteError as e:
            self.view.set_led_enabled(False)
            self.view.set_status("Estado: Sin conexion")
            QMessageBox.critical(self.view, "Error", str(e))


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    controller = LedController()
    controller.view.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
