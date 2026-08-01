import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout


class PanelControl(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Panel de Control")
        self.resize(400, 300)

        self.label = QLabel("Panel de Control", self)
        self.button = QPushButton("Presionar", self)
        self.button.clicked.connect(self.on_button_clicked)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        self.setLayout(layout)

    def on_button_clicked(self):
        self.label.setText("¡Botón presionado!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PanelControl()
    window.show()
    sys.exit(app.exec_())
