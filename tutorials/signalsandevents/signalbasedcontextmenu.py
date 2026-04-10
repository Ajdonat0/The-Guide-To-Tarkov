from PyQt5.QtWidgets import QAction, QApplication, QLabel, QMainWindow, QMenu, QPushButton
from PyQt5.QtCore import Qt

import sys


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.show()

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.on_context_menu)

    def on_context_menu(self, pos):
        context = QMenu(self)
        context.addAction(QAction("test 1", self))
        context.addAction(QAction("test 2", self))
        context.addAction(QAction("test 3", self))
        context.exec(self.mapToGlobal(pos))
    
    def mousePressEvent(self, event):
        print("Mouse pressed!")
        super().mousePressEvent(event)

    class CustomButton(QPushButton):
         def mousePressEvent(self, e):
            e.accept()
            
    class CustomButton(QPushButton):
        def event(self, e):
            e.ignore()

app = QApplication(sys.argv)

window = MainWindow()
window.show()

app.exec()

