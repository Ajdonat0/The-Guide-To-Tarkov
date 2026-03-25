
#For command line arguments.
import sys

from PyQt5.QtCore import QSize, Qt
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton
from random import choice 
class MainWindow(QMainWindow): 
    def __init__(self,):
        super().__init__()
    
        self.button_is_checked = True
        self.setWindowTitle("The Guide To Tarkov")
        
        self.button = QPushButton("Press Me!")
        self.button.setCheckable(True)
        self.button.clicked.connect(self.the_button_was_clicked)
        self.button.clicked.connect(self.the_button_was_toggled)
        self.button.setChecked(self.button_is_checked)

        self.setFixedSize(400, 300)

        #Sets the central widget of the Window.
        self.setCentralWidget(self.button)

    def the_button_was_clicked(self):
        self.button.setText("You already pressed me!")
        self.button.setEnabled(False)

        self.setWindowTitle("You clicked the button!")

    def the_button_was_toggled(self, checked):
        self.the_button_is_checked = checked

        print(checked)
app = QApplication(sys.argv)

window = MainWindow()
window.show()

app.exec()
