import sys
from PyQt5.QtWidgets import QProgressBar, QMainWindow, QLineEdit, QHBoxLayout, QWidget, QPushButton, QApplication, QLabel, QVBoxLayout, QStackedLayout
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QPalette, QColor, QPixmap
from layout_colorwidget import Color
import pymongo
myClient = pymongo.MongoClient("mongodb://localhost:27017/")
mydb = myClient["the_guide_to_tarkov"]
class MainWindow(QMainWindow): 
    def __init__(self):
        super().__init__()
        self.setWindowTitle("The Guide to Tarkov: Dashboard")

        layout1  = QHBoxLayout() # Left Main Layout 

        print(myClient.list_database_names())

        lvl_logo_display  = QLabel() # Lvl Logo Widget
        lvl_logo_display.setPixmap(QPixmap('bear_logo_1.webp'))
        username_display  = Color('grey') # Username Display Left Sub Widget
        user_lvl_display  = QLabel("Placeholder") # Lvl Display and Modify Left Sub Widget
        user_lvl_increase = QPushButton('Up')
        user_lvl_decrease = QPushButton('Down')
        dashboard_screen_button_background  = QPushButton('Dashboard') # Dashboard Screen Button Left Sub Widget 
        story_chapter_screen_button_background  = QPushButton('Story Chapters') # Story Chapter Screen Button Left Sub Widget
        tasks_screen_button_background = QPushButton('Tasks')# Tasks Screen Button Left Sub Widget 
        user_screen_button_background = QPushButton('User') # User Screen Button Left Sub Widget 
        page_select_space = Color('black')
        lvl_logo_display.setFixedSize(QSize(200, 100))
        username_display.setFixedSize(QSize(200, 50))
        user_lvl_display.setFixedSize(QSize(100, 50))
        dashboard_screen_button_background.setFixedSize(QSize(200, 50))
        story_chapter_screen_button_background.setFixedSize(QSize(200, 50))
        tasks_screen_button_background.setFixedSize(QSize(200, 50))
        user_screen_button_background.setFixedSize(QSize(200, 50))
        page_select_space.setFixedSize(QSize(200, 50))
        task_progress_display = QProgressBar()
        

        layout5  = QHBoxLayout() # Lvl Logo Left Sub Layout
        layout6  = QHBoxLayout() # Username Display Left Sub Layout
        layout7  = QHBoxLayout() # Lvl Display and Modify Left Sub Layout
        
        layout7.addWidget(user_lvl_display)
        layout71 = QVBoxLayout()
        layout71.addWidget(user_lvl_increase)
        layout71.addWidget(user_lvl_decrease)
        layout7.addLayout(layout71)
        layout8  = QHBoxLayout() # Dashboard Screen Button Left Sub Layout 
        layout8.addWidget(dashboard_screen_button_background)
        
        layout9  = QHBoxLayout() # Story Chapter Screen Button Left Sub Layout
        layout10 = QHBoxLayout() # Tasks Screen Button Left Sub Layout x
        layout11 = QHBoxLayout() # User Screen Button Left Sub Layout 
        stackedLayerTest = QStackedLayout()
        stackedLayerTest.addWidget(Color('grey'))
        stackedLayerTest.addChildLayout(layout7)
        
        layout2  = QVBoxLayout() # Right Main Layout 
        layout3  = QVBoxLayout() # Right Top Sub Layout
        layout4  = QHBoxLayout() # Right Bottom Sub Layout
        layout12 = QHBoxLayout() # Tasks Percentage Display Layout
        layout13 = QHBoxLayout() # Objective Completion Display Layout 
        layout14 = QHBoxLayout() # Kapa Progress Display Layout
        layout15 = QHBoxLayout() # Ending Progress Display Layout 
        layout16 = QHBoxLayout() # Game Progress Display Layout 


        layout2.addWidget(lvl_logo_display)
        layout2.addWidget(username_display)
        layout2.addLayout(stackedLayerTest)
        layout2.addLayout(layout8)
        layout2.addWidget(story_chapter_screen_button_background)
        layout2.addWidget(tasks_screen_button_background)
        layout2.addWidget(user_screen_button_background)
        
        
        

        layout1.addLayout(layout2)
        
        layout4.addWidget(task_progress_display)
        layout4.addWidget(Color('blue'))

        layout3.addLayout(layout4)
        layout3.addWidget(Color('red'))
        layout3.addWidget(Color('blue'))
        layout3.addWidget(Color('yellow'))

        layout1.addLayout(layout3)

        self.setFixedSize(800, 500)

        

        widget = QWidget()
        widget.setLayout(layout1)
        self.setCentralWidget(widget)






app = QApplication(sys.argv)

window = MainWindow()
window.show()
app.exec()
