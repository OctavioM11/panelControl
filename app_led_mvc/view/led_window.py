from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

PINS = [13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2]

STYLE = """
QWidget {
    background-color: #0d1117;
    color: #c9d1d9;
    font-family: 'Consolas';
    font-size: 15px;
}
QLabel#Title {
    color: #58a6ff;
    font-size: 20px;
    font-weight: bold;
    letter-spacing: 2px;
}
QLabel#Status {
    color: #8b949e;
    font-size: 15px;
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
    font-size: 17px;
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


class LedWindow(QWidget):
    connect_requested = pyqtSignal(str, int)
    refresh_requested = pyqtSignal()
    toggle_requested = pyqtSignal()
    closed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Control LED con PyQt5 + Firmata")
        self.resize(380, 300)
        self._build_ui()

    def _build_ui(self):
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

        self.refresh_button = QPushButton("Actualizar", self)
        self.refresh_button.clicked.connect(self.refresh_requested.emit)

        self.pin_label = QLabel("Pin:", self)
        self.pin_combo = QComboBox(self)
        self.pin_combo.addItems([str(p) for p in PINS])
        self.pin_combo.setCurrentIndex(PINS.index(13))

        self.connect_button = QPushButton("Conectar", self)
        self.connect_button.setObjectName("ConnectButton")
        self.connect_button.clicked.connect(self._on_connect_clicked)

        self.led_button = QPushButton("ENCENDER", self)
        self.led_button.setObjectName("LedButton")
        self.led_button.setEnabled(False)
        self.led_button.clicked.connect(self.toggle_requested.emit)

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

    def _on_connect_clicked(self):
        self.connect_requested.emit(self.current_port(), self.current_pin())

    def set_ports(self, ports):
        self.port_combo.clear()
        self.port_combo.addItems(ports)

    def current_port(self):
        return self.port_combo.currentText()

    def current_pin(self):
        return int(self.pin_combo.currentText())

    def set_status(self, text):
        self.status_label.setText(text)

    def set_connecting(self, connecting):
        self.connect_button.setEnabled(not connecting)
        self.connect_button.setText("Conectando..." if connecting else "Conectar")
        self.port_combo.setEnabled(not connecting)
        self.pin_combo.setEnabled(not connecting)
        self.refresh_button.setEnabled(not connecting)

    def set_led_enabled(self, enabled):
        self.led_button.setEnabled(enabled)

    def set_led_on(self, on):
        self.led_button.setText("APAGAR" if on else "ENCENDER")
        self.led_button.setProperty("on", "true" if on else "false")
        self.led_indicator.setProperty("on", "true" if on else "false")
        self.repaint_styles()

    def repaint_styles(self):
        self.led_button.style().unpolish(self.led_button)
        self.led_button.style().polish(self.led_button)
        self.led_indicator.style().unpolish(self.led_indicator)
        self.led_indicator.style().polish(self.led_indicator)

    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)
