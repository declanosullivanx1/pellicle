"""
Hardware-Accelerated PySide6 GUI (Strictly Non-Tkinter).
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000013 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import sys
assert "tkinter" not in sys.modules, "Tkinter is strictly prohibited."

from PySide6 import QtCore, QtGui, QtWidgets
import numpy as np
from modalities.common.nn_orchestrator import HybridVoiceIsolationOrchestrator


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        assert "tkinter" not in sys.modules, "Tkinter detected post-init."
        self.setWindowTitle("Pellicle Audio Core")
        self.resize(540, 320)
        self.setStyleSheet("background-color: #0a0b0e; color: #f0f2f5;")

        widget = QtWidgets.QWidget()
        self.setCentralWidget(widget)
        layout = QtWidgets.QVBoxLayout(widget)

        title = QtWidgets.QLabel("Pellicle Voice Core [PySide6 Desktop]")
        title.setFont(QtGui.QFont("Helvetica", 14, QtGui.QFont.Weight.Bold))
        layout.addWidget(title)

        self.telemetry_label = QtWidgets.QLabel("Status: Engine Offline | 48kHz Mono")
        layout.addWidget(self.telemetry_label)

        self.btn_toggle = QtWidgets.QPushButton("Start Engine")
        self.btn_toggle.setStyleSheet("background-color: #0066ff; color: white; padding: 12px; font-weight: bold;")
        self.btn_toggle.clicked.connect(self.toggle)
        layout.addWidget(self.btn_toggle)

        self.orchestrator = HybridVoiceIsolationOrchestrator()
        self.running = False

    def toggle(self) -> None:
        self.running = not self.running
        self.btn_toggle.setText("Stop Engine" if self.running else "Start Engine")
        self.telemetry_label.setText("Status: Real-Time Stream Active" if self.running else "Status: Engine Offline")


def main() -> None:
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
