import sys
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QLabel
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QThread
from next_Gen_Mouse import Next_Gen_Mouse

class MouseThread(QThread):
    def __init__(self, vm):
        super().__init__()
        self.vm = vm

    def run(self):
        self.vm.start()

class App(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Next Gen Mouse")
        self.setGeometry(100, 100, 400, 200)
        self.setStyleSheet("background-color: #f0f0f0;")
        self.initUI()
        self.vm = Next_Gen_Mouse()
        self.thread = None

    def initUI(self):
        layout = QVBoxLayout()

        self.label = QLabel("Control the Next_Genenration_Mouse")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setFont(QFont("Arial", 14))
        layout.addWidget(self.label)

        self.start_btn = QPushButton("Start")
        self.start_btn.setFont(QFont("Arial", 12))
        self.start_btn.setStyleSheet("background-color: green; color: white;")
        self.start_btn.clicked.connect(self.start_mouse)
        layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setFont(QFont("Arial", 12))
        self.stop_btn.setStyleSheet("background-color: red; color: white;")
        self.stop_btn.clicked.connect(self.stop_mouse)
        self.stop_btn.setEnabled(False)
        layout.addWidget(self.stop_btn)

        self.setLayout(layout)

    def start_mouse(self):
        self.thread = MouseThread(self.vm)
        self.thread.start()
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

    def stop_mouse(self):
        if self.thread:
            self.thread.terminate()
            self.thread = None
        self.vm.stop()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec_())
