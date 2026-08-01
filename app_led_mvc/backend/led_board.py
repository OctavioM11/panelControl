import inspect

from PyQt5.QtCore import QObject, QThread, pyqtSignal

from pyfirmata import Arduino
from serial.tools import list_ports

if not hasattr(inspect, "getargspec"):
    inspect.getargspec = lambda func: inspect.getfullargspec(func)[:4]


def list_serial_ports():
    return [p.device for p in list_ports.comports()]


class LedWriteError(Exception):
    pass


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


class LedBoard(QObject):
    connected = pyqtSignal(str)
    connect_failed = pyqtSignal(str)
    state_changed = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker = None
        self._on = False

    @property
    def is_on(self):
        return self._on

    @property
    def is_busy(self):
        return self._worker is not None and self._worker.isRunning()

    def connect(self, port, pin):
        self.disconnect()
        self._worker = BoardWorker(port, pin)
        self._worker.connected.connect(self.connected)
        self._worker.connect_failed.connect(self.connect_failed)
        self._worker.start()

    def disconnect(self):
        if self._worker is not None:
            if self._worker.isRunning():
                self._worker.wait(3000)
            self._worker.cleanup()
            self._worker = None
        if self._on:
            self._on = False
            self.state_changed.emit(False)

    def toggle(self):
        if self._worker is None or self._worker.led_pin is None:
            return
        value = 0 if self._on else 1
        try:
            self._worker.led_pin.write(value)
        except Exception as e:
            self.disconnect()
            raise LedWriteError(f"No se pudo comunicar con el Arduino:\n{e}")
        self._on = not self._on
        self.state_changed.emit(self._on)
