import sys

from PyQt5.QtCore import QThread, Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from pyfirmata import OUTPUT, Arduino
from serial.tools import list_ports

PINS = [13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2]

STYLE = """
QWidget {
    background-color: #0d1117;
    color: #c9d1d9;
    font-family: 'Consolas';
    font-size: 13px;
}
QLabel#Title {
    color: #58a6ff;
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 2px;
}
QLabel#Status {
    color: #8b949e;
    font-size: 13px;
}
QLabel#LedIndicator {
    border: 3px solid #30363d;
    border-radius: 18px;
    background-color: #21262d;
}
QLabel#LedIndicator[on="true"] {
    background-color: #3fb950;
    border-color: #2ea043;
}
QComboBox {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 10px;
    min-width: 90px;
}
QComboBox:hover {
    border-color: #58a6ff;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox QAbstractItemView {
    background-color: #161b22;
    selection-background-color: #1f6feb;
}
QPushButton {
    background-color: #21262d;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 8px 14px;
    color: #c9d1d9;
}
QPushButton:hover {
    border-color: #58a6ff;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #1f6feb;
}
QPushButton:disabled {
    background-color: #161b22;
    color: #484f58;
    border-color: #21262d;
}
QPushButton#LedButton {
    background-color: #f85149;
    border: 1px solid #f85149;
    border-radius: 8px;
    color: #ffffff;
    font-size: 15px;
    font-weight: bold;
    padding: 14px;
}
QPushButton#LedButton:hover {
    background-color: #ff7b72;
}
QPushButton#LedButton[on="true"] {
    background-color: #3fb950;
    border-color: #3fb950;
}
QPushButton#LedButton[on="true"]:hover {
    background-color: #56d364;
}
QPushButton#ConnectButton {
    background-color: #1f6feb;
    border: 1px solid #1f6feb;
    color: #ffffff;
}
QPushButton#ConnectButton:hover {
    background-color: #388bfd;
}
"""


class BoardWorker(QThread):
    connected = pyqtSignal(str)
    connect_failed = pyqtSignal(str)

    def __init__(self, port, pin):
        super().__init__()
        self.port = port
        self.pin = pin
        self.board = None
        self.led_pin = None

    def run(self):
        try:
            self.board = Arduino(self.port)
            self.led_pin = self.board.get_pin(f"d:{self.pin}:o")
        except Exception as e:
            self.board = None
            self.led_pin = None
            self.connect_failed.emit(f"No se pudo conectar a {self.port}:\n{e}")
            return
        self.connected.emit(self.port)

    def cleanup(self):
        if self.led_pin:
            try:
                self.led_pin.write(0)
            except Exception:
                pass
        if self.board:
            try:
                self.board.exit()
            except Exception:
                pass
        self.board = None
        self.led_pin = None


class ControlLed(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Control LED con PyQt5 + Firmata")
        self.resize(380, 300)

        self.worker = None
        self.led_on = False

        self.title_label = QLabel("SISTEMA DOMOTICO - CONTROL LED", self)
        self.title_label.setObjectName("Title")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.status_label = QLabel("Estado: Sin conexion", self)
        self.status_label.setObjectName("Status")

        self.led_indicator = QLabel(self)
        self.led_indicator.setObjectName("LedIndicator")
        self.led_indicator.setFixedSize(36, 36)
        self.led_indicator.setAlignment(Qt.AlignCenter)

        self.port_label = QLabel("Puerto:", self)
        self.port_combo = QComboBox(self)
        self.refresh_ports()

        self.refresh_button = QPushButton("Actualizar", self)
        self.refresh_button.clicked.connect(self.refresh_ports)

        self.pin_label = QLabel("Pin:", self)
        self.pin_combo = QComboBox(self)
        self.pin_combo.addItems([str(p) for p in PINS])
        self.pin_combo.setCurrentIndex(PINS.index(13))

        self.connect_button = QPushButton("Conectar", self)
        self.connect_button.setObjectName("ConnectButton")
        self.connect_button.clicked.connect(self.connect_board)

        self.led_button = QPushButton("ENCENDER", self)
        self.led_button.setObjectName("LedButton")
        self.led_button.setEnabled(False)
        self.led_button.clicked.connect(self.toggle_led)

        port_layout = QHBoxLayout()
        port_layout.addWidget(self.port_label)
        port_layout.addWidget(self.port_combo, 1)
        port_layout.addWidget(self.refresh_button)

        pin_layout = QHBoxLayout()
        pin_layout.addWidget(self.pin_label)
        pin_layout.addWidget(self.pin_combo, 1)

        indicator_layout = QHBoxLayout()
        indicator_layout.addStretch()
        indicator_layout.addWidget(self.led_indicator)
        indicator_layout.addStretch()

        layout = QVBoxLayout()
        layout.addWidget(self.title_label)
        layout.addSpacing(8)
        layout.addWidget(self.status_label)
        layout.addLayout(indicator_layout)
        layout.addSpacing(8)
        layout.addLayout(port_layout)
        layout.addLayout(pin_layout)
        layout.addWidget(self.connect_button)
        layout.addWidget(self.led_button)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

    def refresh_ports(self):
        self.port_combo.clear()
        self.port_combo.addItems([p.device for p in list_ports.comports()])

    def set_connecting(self, connecting):
        self.connect_button.setEnabled(not connecting)
        self.connect_button.setText("Conectando..." if connecting else "Conectar")
        self.port_combo.setEnabled(not connecting)
        self.pin_combo.setEnabled(not connecting)
        self.refresh_button.setEnabled(not connecting)

    def connect_board(self):
        if self.worker is not None and self.worker.isRunning():
            return
        if self.worker is not None and self.worker.board is not None:
            self.worker.cleanup()
        port = self.port_combo.currentText()
        if not port:
            QMessageBox.warning(self, "Error", "No hay puertos COM disponibles.")
            return
        pin = int(self.pin_combo.currentText())
        self.set_connecting(True)
        self.status_label.setText("Estado: Conectando...")
        self.worker = BoardWorker(port, pin)
        self.worker.connected.connect(self.on_connected)
        self.worker.connect_failed.connect(self.on_connect_failed)
        self.worker.start()

    def on_connected(self, port):
        self.set_connecting(False)
        self.led_button.setEnabled(True)
        self.status_label.setText(
            f"Estado: Conectado a {port} (pin {self.pin_combo.currentText()})"
        )

    def on_connect_failed(self, message):
        self.set_connecting(False)
        self.led_button.setEnabled(False)
        self.status_label.setText("Estado: Sin conexion")
        QMessageBox.critical(self, "Error de conexion", message)

    def reset_connection(self):
        if self.worker is not None:
            self.worker.cleanup()
        self.led_on = False
        self.led_button.setText("ENCENDER")
        self.led_button.setProperty("on", "false")
        self.led_indicator.setProperty("on", "false")
        self.repaint_styles()
        self.led_button.setEnabled(False)
        self.status_label.setText("Estado: Sin conexion")

    def repaint_styles(self):
        self.led_button.style().unpolish(self.led_button)
        self.led_button.style().polish(self.led_button)
        self.led_indicator.style().unpolish(self.led_indicator)
        self.led_indicator.style().polish(self.led_indicator)

    def toggle_led(self):
        if self.worker is None or self.worker.led_pin is None:
            return
        value = 0 if self.led_on else 1
        try:
            self.worker.led_pin.write(value)
        except Exception as e:
            QMessageBox.critical(
                self, "Error", f"No se pudo comunicar con el Arduino:\n{e}"
            )
            self.reset_connection()
            return
        self.led_on = not self.led_on
        if self.led_on:
            self.led_button.setText("APAGAR")
            self.led_button.setProperty("on", "true")
            self.led_indicator.setProperty("on", "true")
            self.status_label.setText(
                f"Estado: LED encendido ({self.port_combo.currentText()})"
            )
        else:
            self.led_button.setText("ENCENDER")
            self.led_button.setProperty("on", "false")
            self.led_indicator.setProperty("on", "false")
            self.status_label.setText(
                f"Estado: LED apagado ({self.port_combo.currentText()})"
            )
        self.repaint_styles()

    def closeEvent(self, event):
        if self.worker is not None:
            self.worker.cleanup()
            self.worker.wait(3000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = ControlLed()
    window.show()
    sys.exit(app.exec_())
