from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton
from PyQt5.QtCore import QSize, Qt
#For command line arguments.
import sys

app = QApplication(sys.argv)

#Testing a Qt Widget Window 
window = QMainWindow()
window.show() # Apparently windows are hidden by default so make sure to show.

#Start the event loop
app.exec()