from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QLineEdit, QVBoxLayout, QWidget

import sys

class MainWIndow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("The Guide to Tarkov")

        self.lable = QLabel()

        self.input = QLineEdit()
        self.input.textChanged.connect(self.lable.setText)

        layout = QVBoxLayout()
        layout.addWidget(self.input)
        layout.addWidget(self.lable)

        container = QWidget()
        container.setLayout(layout)

        self.setCentralWidget(container)

app = QApplication(sys.argv)
window = MainWIndow()
window.show()

app.exec()