import sys
from PyQt5.QtGui import QPalette, QColor, QPixmap

from PyQt5.QtWidgets import *
from PyQt5.QtCore import QRect, Qt, QSize


from layout_colorwidget import Color

class UserInterface(QWidget):
    
    #Travel from Screen to Screen
    def display_traverse(self, index): 
        self.traverse_action.setCurrentIndex(index)

    #The intial window setup.
    def setUpUserInterface(self, Main):

        Main.setObjectName("Main")
        Main.setFixedSize(1000, 600)

        self.width = 1000
        self.height = 500

        self.setFixedSize(self.width, self.height)

        self.menu = QStackedLayout()

        self.mainMenu = QWidget()
        self.dataMenu = QWidget()

        self.mainMenuUi()
        self.dataMenuUi()

        self.menu.addWidget(self.mainMenu)
        self.menu.addWidget(self.dataMenu)


    # Main menu construction
    def mainMenuUi(self): 
        self.setWindowTitle("The Guide to Tarkov: Main Menu")
        self.mainMenu.setFixedSize(self.width, self.height)
        self.mainMenuText = QLabel(self.mainMenu)
        self.mainMenuText.setGeometry(QRect(30, 120, 480, 200))
        self.mainMenuText.setAlignment(Qt.AlignLeading|Qt.AlignLeft|Qt.AlignTop)
        self.mainMenuText.setText("The Guide to Tarkov")
        self.dashBoardScreenButton = QPushButton("Dashboard", self.mainMenu)

        self.dashBoardScreenButton.setGeometry(140, 180, 200, 30)

    # Data menu (The left sidebar to traverse )
    def dataMenuUi(self):

        self.dataMenuUi_layout = QGridLayout()

        self.dataMenu.setFixedSize(self.width, self.height)
        self.backToMainMenuButton = QPushButton("Back to main menu")
        self.backToMainMenuButton.setGeometry(QRect(10, 10, 200, 30))
        self.backToMainMenuButton.setFixedSize(200, 30)
        player_lvl = 65
        lvl_logo_display  = QLabel()
        lvl_display = QLabel("Player Level: " + str(player_lvl))


        if(player_lvl < 5):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/bear_logo_1.webp'))
        elif(player_lvl >= 5 and player_lvl < 10):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_2'))
        elif(player_lvl >= 10 and player_lvl < 15):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_3'))
        elif(player_lvl >= 15 and player_lvl < 20):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_4'))
        elif(player_lvl >= 20 and player_lvl < 25):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_5'))
        elif(player_lvl >= 25 and player_lvl < 30):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_6'))
        elif(player_lvl >= 30 and player_lvl < 35):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_7'))
        elif(player_lvl >= 35 and player_lvl < 40):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_8'))
        elif(player_lvl >= 40 and player_lvl < 45):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_9'))
        elif(player_lvl >= 45 and player_lvl < 50):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_10'))
        elif(player_lvl >= 50 and player_lvl < 55):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_11'))
        elif(player_lvl >= 55 and player_lvl < 60):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_12'))
        elif(player_lvl >= 60 and player_lvl < 65):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_13'))
        elif(player_lvl >= 65 and player_lvl < 70):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_14'))
        elif(player_lvl >= 70 and player_lvl < 75):
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_15'))
        else: 
            lvl_logo_display.setPixmap(QPixmap('/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/lvl_logo_16'))







        self.sideBarButtons = QListWidget()
        self.sideBarButtons.setGeometry(QRect(10,100,200,30))
        self.sideBarButtons.setFixedWidth(200)
        self.sideBarButtons.insertItem(0,"Dashboard")
        self.sideBarButtons.insertItem(1,"Story Chapters")
        self.sideBarButtons.insertItem(2,"Tasks")
        self.sideBarButtons.insertItem(3,"User")
        
        
        self.sideBarButtons.setUniformItemSizes(True)
        # I hate styling so much 
        self.sideBarButtons.setStyleSheet("""
            QListWidget {
            border: none;
            background-color: #1a1a1a;
        }
        QListWidget::item {
            color: #cccccc;
            font-size: 13px;
            font-weight: bold;
            border-bottom: 1px solid #333;
            padding-left: 10px;
        }
        QListWidget::item:selected {
            background-color: #c4a456;
            color: #000000;
        }
        QListWidget::item:hover {
            background-color: #2e2e2e;
            color: #ffffff;
        }
""")


        
        self.sideBarButtons.currentRowChanged.connect(self.display_traverse)

        sidebar_height = self.height  
        num_items = self.sideBarButtons.count()
        item_height = 70  #I cannot for the life of me get the bars to change dynamically for the window size so it is satying fixed 

        for i in range(self.sideBarButtons.count()):
            item = self.sideBarButtons.item(i)
            item.setSizeHint(QSize(200, item_height))


        #CReating each screen so it is done once and you dont need to remake it every time.
        self.dashboard_container = QWidget()
        self.story_chapters_container = QWidget()
        self.taks_container = QWidget()
        self.user_container = QWidget() 

        #Actually making / calling the screens 
        self.dashboardUi()
        self.storyChaptersUi()
        self.tasksUi()
        self.userUi()
    
        # Changes the screen based upon what button is pressed in the side bar menu 
        self.traverse_action = QStackedWidget() 
        self.traverse_action.addWidget(self.dashboard_container)
        self.traverse_action.addWidget(self.story_chapters_container)
        self.traverse_action.addWidget(self.taks_container)
        self.traverse_action.addWidget(self.user_container)
        self.traverse_action.setCurrentIndex(0)

        #Back to main menu button 
        self.sideBarButtons_left_layout = QVBoxLayout()
        self.sideBarButtons_left_layout.addWidget(self.backToMainMenuButton)
        
        #Level logo and Player Level Display 
        self.sideBarButtons_left_layout.addWidget(lvl_logo_display)
        self.sideBarButtons_left_layout.addWidget(lvl_display)


        #Add everyhting together 
        self.sideBarButtons_left_layout.addWidget(self.sideBarButtons)
        self.dataMenuUi_layout.addLayout(self.sideBarButtons_left_layout,0,0,1,1)
        self.dataMenuUi_layout.addWidget(self.traverse_action,0,1,1,1)
        self.dataMenu.setLayout(self.dataMenuUi_layout)

    #Dashbioard menu where progress is displayed.
    def dashboardUi(self):
        self.setWindowTitle("The Guide to Tarkov: Dashboard")

        self.dashboard_layout = QVBoxLayout()
        self.dashboard_layout.setSpacing(10)
        self.dashboard_layout.setContentsMargins(10, 10, 10, 10)

    #Top Vertical Section (split tasks / obejctives) 
        top_section = QHBoxLayout()
        top_section.setSpacing(10)

    #Top Vertical Left — Tasks
        top_left = QVBoxLayout()
        tasks_label = QLabel("Tasks Completed")
        tasks_label.setAlignment(Qt.AlignCenter)
        self.tasksProgressBar = QProgressBar()
        self.tasksProgressBar.setRange(0, 485)
        self.tasksProgressBar.setValue(245) #Replaced with dataase value 
        tasks_counter = QLabel(f"{self.tasksProgressBar.value()} / {self.tasksProgressBar.maximum()}")
        tasks_counter.setAlignment(Qt.AlignCenter)
        top_left.addWidget(tasks_label)
        top_left.addWidget(self.tasksProgressBar)
        top_left.addWidget(tasks_counter)

    #Top Vertical Right — Objectives
        top_right = QVBoxLayout()
        objectives_label = QLabel("Objectives Completed")
        objectives_label.setAlignment(Qt.AlignCenter)
        self.objectivesProgressBar = QProgressBar()
        self.objectivesProgressBar.setRange(0, 1458)
        self.objectivesProgressBar.setValue(80) #Replaced with dataase value 
        objectives_counter = QLabel(f"{self.objectivesProgressBar.value()} / {self.objectivesProgressBar.maximum()}")
        objectives_counter.setAlignment(Qt.AlignCenter)
        top_right.addWidget(objectives_label)
        top_right.addWidget(self.objectivesProgressBar)
        top_right.addWidget(objectives_counter)

        top_section.addLayout(top_left)
        top_section.addLayout(top_right)


        #Cant finish until I make user screen and Story Chaoters Screen so the user can select ending wanted.
        #KAppa progression 
        kappa_section = QVBoxLayout()
        kappa_label = QLabel("Kappa Progression")
        kappa_label.setAlignment(Qt.AlignCenter)
        self.kappaProgressBar = QProgressBar()
        self.kappaProgressBar.setRange(0, 257) 
        self.kappaProgressBar.setValue(40) #Replaced with dataase value 
        kappa_counter = QLabel(f"{self.kappaProgressBar.value()} / {self.kappaProgressBar.maximum()}")
        kappa_counter.setAlignment(Qt.AlignCenter)
        kappa_section.addWidget(kappa_label)
        kappa_section.addWidget(self.kappaProgressBar)
        kappa_section.addWidget(kappa_counter)

        #Ending progression bar.
        ending_section = QVBoxLayout()
        ending_label = QLabel("Ending Progression")
        ending_label.setAlignment(Qt.AlignCenter)
        self.endingProgressBar = QProgressBar()
        self.endingProgressBar.setRange(0, 100)
        self.endingProgressBar.setValue(60) #Replaced with dataase value 
        ending_counter = QLabel(f"{self.endingProgressBar.value()} / {self.endingProgressBar.maximum()}")
        ending_counter.setAlignment(Qt.AlignCenter)
        ending_section.addWidget(ending_label)
        ending_section.addWidget(self.endingProgressBar)
        ending_section.addWidget(ending_counter)

    # Total Grame progress: Tbh Dont know how to track atm and is a nice to have at this point. 
    #    total_section = QVBoxLayout()
    #    total_label = QLabel("Game Progress (Total)")
    #    total_label.setAlignment(Qt.AlignCenter)
    #    self.totalProgressBar = QProgressBar()
    #    self.totalProgressBar.setRange(0, 100)
    #    self.totalProgressBar.setValue(50)
    #    total_counter = QLabel(f"{self.totalProgressBar.value()} / {self.totalProgressBar.maximum()}")
    #    total_counter.setAlignment(Qt.AlignCenter)
    #    total_section.addWidget(total_label)
    #    total_section.addWidget(self.totalProgressBar)
    #    total_section.addWidget(total_counter)

        #Add all of the sections of the Dashboard rtogether 
        self.dashboard_layout.addLayout(top_section)
        self.dashboard_layout.addLayout(kappa_section)
        self.dashboard_layout.addLayout(ending_section)
    #   self.dashboard_layout.addLayout(total_section)

    #More god damned styling so I can have each progress bar colored. I hate myself. 
        self.tasksProgressBar.setTextVisible(False)
        self.tasksProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #c4a456; border-radius: 4px; }
        """)

        self.objectivesProgressBar.setTextVisible(False)
        self.objectivesProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #2980b9; border-radius: 4px; }
        """)

        self.kappaProgressBar.setTextVisible(False)
        self.kappaProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #c0392b; border-radius: 4px; }
        """)

        self.endingProgressBar.setTextVisible(False)
        self.endingProgressBar.setStyleSheet("""
           QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
           QProgressBar::chunk { background-color: #8e44ad; border-radius: 4px; }
        """)

        #Game progress bar styling that I have since decided to depricate 
        #self.totalProgressBar.setTextVisible(False)
        #self.totalProgressBar.setStyleSheet("""
        #    QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
        #    QProgressBar::chunk { background-color: #27ae60; border-radius: 4px; }
        #""")
        
        #Add layout tothe containeer 
        self.dashboard_container.setLayout(self.dashboard_layout)    

   



       
    #Place Holder for now. 
    def storyChaptersUi(self):

        self.storyChapters_Layout = QVBoxLayout()
        self.storyChapters_button = QPushButton('Story Chapter Placeholder')
        self.storyChapters_Layout.addWidget(self.storyChapters_button)
        self.story_chapters_container.setLayout(self.storyChapters_Layout)



    def tasksUi(self):
        self.task_layout = QVBoxLayout()
        self.task_layout.setSpacing(8)
        self.task_layout.setContentsMargins(10, 10, 10, 10)

        #  Top Vertical Section conatining the progress bar for tasks and Kapa 
        top_section = QHBoxLayout()
        top_section.setSpacing(10)

        # Top Left — Tasks progress
        top_left = QVBoxLayout()
        tasks_label = QLabel("Tasks Completed")
        tasks_label.setAlignment(Qt.AlignCenter)
        self.taskScreenProgressBar = QProgressBar()
        self.taskScreenProgressBar.setRange(0, 485)
        self.taskScreenProgressBar.setValue(245)
        self.taskScreenProgressBar.setTextVisible(False)
        self.taskScreenProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #c4a456; border-radius: 4px; }
        """)
        task_counter = QLabel(f"{self.taskScreenProgressBar.value()} / {self.taskScreenProgressBar.maximum()}")
        task_counter.setAlignment(Qt.AlignCenter)
        top_left.addWidget(tasks_label)
        top_left.addWidget(self.taskScreenProgressBar)
        top_left.addWidget(task_counter)

        # Top Right — Kappa progress
        top_right = QVBoxLayout()
        kappa_label = QLabel("Kappa Progression")
        kappa_label.setAlignment(Qt.AlignCenter)
        self.taskKappaProgressBar = QProgressBar()
        self.taskKappaProgressBar.setRange(0, 257)
        self.taskKappaProgressBar.setValue(40)
        self.taskKappaProgressBar.setTextVisible(False)
        self.taskKappaProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #c0392b; border-radius: 4px; }
        """)
        kappa_counter = QLabel(f"{self.taskKappaProgressBar.value()} / {self.taskKappaProgressBar.maximum()}")
        kappa_counter.setAlignment(Qt.AlignCenter)
        top_right.addWidget(kappa_label)
        top_right.addWidget(self.taskKappaProgressBar)
        top_right.addWidget(kappa_counter)

        top_section.addLayout(top_left)
        top_section.addLayout(top_right)

        # ── FILTER SECTION ────────────────────────────────────────────
        filter_section = QHBoxLayout()
        filter_section.setSpacing(10)

        # Trader filter
        trader_label = QLabel("Trader:")
        self.traderFilter = QComboBox()
        self.traderFilter.addItems([
            "All Traders", "Prapor", "Therapist", "Skier", "Peacekeeper",
            "Mechanic", "Ragman", "Jaeger", "Fence", "Lightkeeper"
        ])

        # Map filter
        map_label = QLabel("Map:")
        self.mapFilter = QComboBox()
        self.mapFilter.addItems([
            "All Maps", "Customs", "Factory", "Woods", "Shoreline",
            "Interchange", "Reserve", "Labs", "Lighthouse", "Streets of Tarkov",
            "Ground Zero", "N/A"
        ])

        # Status filter
        status_label = QLabel("Status:")
        self.statusFilter = QComboBox()
        self.statusFilter.addItems(["All", "Available", "Locked", "Completed"])

        # Kappa filter
        self.kappaFilter = QCheckBox("Kappa Required Only")

        filter_section.addWidget(trader_label)
        filter_section.addWidget(self.traderFilter)
        filter_section.addWidget(map_label)
        filter_section.addWidget(self.mapFilter)
        filter_section.addWidget(status_label)
        filter_section.addWidget(self.statusFilter)
        filter_section.addWidget(self.kappaFilter)
        filter_section.addStretch()

        # The actual task list 
        self.taskListWidget = QTreeWidget()
        self.taskListWidget.setColumnCount(4)
        self.taskListWidget.setHeaderLabels(["Task Name", "Trader", "Map", "Status"])
        self.taskListWidget.setColumnWidth(0, 280)
        self.taskListWidget.setColumnWidth(1, 100)
        self.taskListWidget.setColumnWidth(2, 120)
        self.taskListWidget.setColumnWidth(3, 80)
        self.taskListWidget.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

        self.taskListWidget.setStyleSheet("""
            QTreeWidget {
                background-color: #1a1a1a;
                color: #cccccc;
                border: 1px solid #444;
                font-size: 12px;
            }
            QTreeWidget::item {
                padding: 4px;
                border-bottom: 1px solid #2e2e2e;
            }
            QTreeWidget::item:selected {
                background-color: #c4a456;
                color: #000000;
            }
            QTreeWidget::item:hover {
                background-color: #2e2e2e;
            }
            QHeaderView::section {
                background-color: #2b2b2b;
                color: #cccccc;
                padding: 4px;
                border: 1px solid #444;
                font-weight: bold;
            }
        """)

        # Placeholder tasks until Datavase is connected
        placeholder_tasks = [
            ("Debut", "Prapor", "Customs", "Available", ["Kill 5 scavs on Customs", "Survive and extract"], False),
            ("Shooting Cans", "Prapor", "Factory", "Locked", ["Shoot 20 cans in Factory"], True),
            ("Delivery from the Past", "Prapor", "Customs", "Completed", ["Find documents", "Place documents in cache"], False),
            ("The Punisher Part 1", "Prapor", "Shoreline", "Available", ["Kill 15 scavs on Shoreline"], True),
            ("Spa Tour Part 1", "Therapist", "Shoreline", "Locked", ["Find all resort marked rooms"], True),
            ("Health Care Privacy Part 1", "Therapist", "Customs", "Available", ["Find medical docs"], True),
            ("Shortage", "Therapist", "N/A", "Locked", ["Find medical supplies"], True),
        ]

        for task_name, trader, map_name, status, objectives, kappa_boolean in placeholder_tasks:
            parent = QTreeWidgetItem(self.taskListWidget)
            checkbox = QCheckBox()
            complete_button = QPushButton("Complete")
            parent.setText(1, trader)
            parent.setText(2, map_name)
            parent.setText(3, status)
            self.taskListWidget.setItemWidget(parent, 0, self._makeTaskRow(task_name, status))
            parent.setText(5, str(kappa_boolean))
            
            for obj in objectives:
                child = QTreeWidgetItem(parent)
                child.setText(0, f"  • {obj}")
                child.setForeground(0, QColor("#888888"))

        

        self.traderFilter.currentIndexChanged.connect(self.applyFilters)
        self.mapFilter.currentIndexChanged.connect(self.applyFilters)
        self.statusFilter.currentIndexChanged.connect(self.applyFilters)
        self.kappaFilter.stateChanged.connect(self.applyFilters)


        self.task_layout.addLayout(top_section)
        self.task_layout.addLayout(filter_section)
        self.task_layout.addWidget(self.taskListWidget)
        self.taks_container.setLayout(self.task_layout)

        
    #FIlter functions 
    def applyFilters(self):
        selected_trader = self.traderFilter.currentText()
        selected_map = self.mapFilter.currentText()
        selected_status = self.statusFilter.currentText()
        kappa_only = self.kappaFilter.isChecked()

        for i in range(self.taskListWidget.topLevelItemCount()):
            item = self.taskListWidget.topLevelItem(i)

            task_name = item.text(0)
            trader = item.text(1)
            map_name = item.text(2)
            status = item.text(3)
            kappa_boolean = item.text(5)

            visible = True

            # Trader filter
            if selected_trader != "All Traders" and trader != selected_trader:
                visible = False

            # Map filter
            if selected_map != "All Maps" and map_name != selected_map:
                visible = False

            # Status filter
            if selected_status != "All" and status != selected_status:
                visible = False

            # Kappa filter 
            if kappa_only:
                
                if kappa_boolean != "True":
                    visible = False

            item.setHidden(not visible)
        


    #Method for making tasks into items to display
    def _makeTaskRow(self, task_name, status):
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)
        checkbox = QCheckBox()
        completetask_button = QPushButton("Complete")
        label = QLabel(task_name)
        label.setStyleSheet("color: #cccccc;")
        layout.addWidget(checkbox)
        layout.addWidget(label)
        layout.addStretch()
        widget.setLayout(layout)
        return widget


    #Place holder for now as I dont have much time 
    def userUi(self):

        self.user_layout = QVBoxLayout()
        self.user_button = QPushButton('User Placeholder')
        self.user_layout.addWidget(self.user_button)
        self.user_container.setLayout(self.user_layout)
    



 #Main Class that is the application run.
class MainWindow(QMainWindow, UserInterface):

    def __init__(self):

        super(MainWindow, self).__init__()

        self.setWindowTitle("The Guide to Tarkov")

        self.setUpUserInterface(self)

        self.backToMainMenuButton.clicked.connect(self.menueWindow)
        self.dashBoardScreenButton.clicked.connect(self.dataMenuWindow)

    def menueWindow(self):
        self.menu.setCurrentIndex(0)
    
    def dataMenuWindow(self):
        self.menu.setCurrentIndex(1)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    M = MainWindow()
    sys.exit(app.exec())







