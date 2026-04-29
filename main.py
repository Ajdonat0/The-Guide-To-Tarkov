import sys
from PyQt5.QtGui import QPalette, QColor, QPixmap

from PyQt5.QtWidgets import *
from PyQt5.QtCore import QRect, Qt, QSize, QThread, pyqtSignal, QObject

from layout_colorwidget import Color
import db_manager
from story_node_detail_dialog import StoryNodeDetailDialog
from task_detail_dialog import TaskDetailDialog

# Seeds the database
class SeedWorker(QObject):
    #Runs the DB Manager in the background 
    finished = pyqtSignal(int, int)   # master_count, client_count
    error    = pyqtSignal(str)

    def run(self):
    
            m, c = db_manager.seed_database(force=False) # Set flase to tru if you want to wipe everyhting and reseed. 
            self.finished.emit(m, c) # Master and client records respectivly 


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

        
        self._start_seed_worker()

    # DB seeding, this was surprisingly annoying to do.
    def _start_seed_worker(self):
        self._seed_thread = QThread()
        self._seed_worker = SeedWorker()
        self._seed_worker.moveToThread(self._seed_thread) #transfers ownership 

        self._seed_thread.started.connect(self._seed_worker.run) # starts 
        self._seed_worker.finished.connect(self._on_seed_done)
        self._seed_worker.error.connect(self._on_seed_error)
        self._seed_worker.finished.connect(self._seed_thread.quit)# Stops the thread loop
        self._seed_worker.error.connect(self._seed_thread.quit) 

        self._seed_thread.start() # launches the thread 

    def _on_seed_done(self, master_count, client_count):
        print(f"[DB] Seed complete — master: {master_count}, client: {client_count}")
        self._load_tasks_from_db()
        self._refresh_dashboard_stats()

    def _on_seed_error(self, msg):
        print(f"[DB] Seed error: {msg}")
        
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
        try:
            user = db_manager.get_user()
            player_lvl = user.get("level", 1)
            username = user.get("username", "null")
        except Exception:
            player_lvl = 1

        
        self.lvl_logo_display = QLabel()
        self.lvl_display = QLabel(str(username) + " Level: " + str(player_lvl))
        lvl_logo_display = self.lvl_logo_display
        lvl_display = self.lvl_display
        self._update_level_display(player_lvl)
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
        self.tasksProgressBar.setValue(0)
        tasks_counter = QLabel(f"{self.tasksProgressBar.value()} / {self.tasksProgressBar.maximum()}")
        tasks_counter.setAlignment(Qt.AlignCenter)
        self.tasks_counter_label = tasks_counter   # keep ref for live updates
        top_left.addWidget(tasks_label)
        top_left.addWidget(self.tasksProgressBar)
        top_left.addWidget(tasks_counter)

    #Top Vertical Right — Objectives
        top_right = QVBoxLayout()
        objectives_label = QLabel("Objectives Completed")
        objectives_label.setAlignment(Qt.AlignCenter)
        self.objectivesProgressBar = QProgressBar()
        self.objectivesProgressBar.setRange(0, 1458)
        self.objectivesProgressBar.setValue(0)
        objectives_counter = QLabel(f"{self.objectivesProgressBar.value()} / {self.objectivesProgressBar.maximum()}")
        objectives_counter.setAlignment(Qt.AlignCenter)
        self.objectives_counter_label = objectives_counter
        top_right.addWidget(objectives_label)
        top_right.addWidget(self.objectivesProgressBar)
        top_right.addWidget(objectives_counter)

        top_section.addLayout(top_left)
        top_section.addLayout(top_right)

        #Cant finish until I make Story Chaoters Screen so the user can select ending wanted.
        #KAppa progression 
        kappa_section = QVBoxLayout()
        kappa_label = QLabel("Kappa Progression")
        kappa_label.setAlignment(Qt.AlignCenter)
        self.kappaProgressBar = QProgressBar()
        self.kappaProgressBar.setRange(0, 257) 
        self.kappaProgressBar.setValue(0)
        kappa_counter = QLabel(f"{self.kappaProgressBar.value()} / {self.kappaProgressBar.maximum()}")
        kappa_counter.setAlignment(Qt.AlignCenter)
        self.kappa_counter_label = kappa_counter
        kappa_section.addWidget(kappa_label)
        kappa_section.addWidget(self.kappaProgressBar)
        kappa_section.addWidget(kappa_counter)

        #Ending progression bar.
        ending_section = QVBoxLayout()
        ending_label = QLabel("Ending Progression")
        ending_label.setAlignment(Qt.AlignCenter)
        self.endingProgressBar = QProgressBar()
        self.endingProgressBar.setRange(0, 26)
        self.endingProgressBar.setValue(0)
        ending_counter = QLabel(f"{self.endingProgressBar.value()} / {self.endingProgressBar.maximum()}")
        ending_counter.setAlignment(Qt.AlignCenter)
        self.ending_counter_label = ending_counter
        ending_section.addWidget(ending_label)
        ending_section.addWidget(self.endingProgressBar)
        ending_section.addWidget(ending_counter)

        #Add all of the sections of the Dashboard rtogether 
        self.dashboard_layout.addLayout(top_section)
        self.dashboard_layout.addLayout(kappa_section)
        self.dashboard_layout.addLayout(ending_section)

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

        #Add layout tothe containeer 
        self.dashboard_container.setLayout(self.dashboard_layout)    

    def _refresh_dashboard_stats(self):
        
        stats = db_manager.get_stats()
        self.tasksProgressBar.setMaximum(max(stats["total_tasks"], 1))
        self.tasksProgressBar.setValue(stats["completed_tasks"])
        self.tasks_counter_label.setText(
            f"{stats['completed_tasks']} / {stats['total_tasks']}"
        )
        self.objectivesProgressBar.setMaximum(max(stats["total_objectives"], 1))
        self.objectivesProgressBar.setValue(stats["completed_objectives"])
        self.objectives_counter_label.setText(
            f"{stats['completed_objectives']} / {stats['total_objectives']}"
        )
        self.kappaProgressBar.setMaximum(max(stats["kappa_tasks"], 1))
        self.kappaProgressBar.setValue(stats["kappa_completed"])
        self.kappa_counter_label.setText(
            f"{stats['kappa_completed']} / {stats['kappa_tasks']}"
        )

        self.endingProgressBar.setMaximum(stats["total_nodes"])
        self.endingProgressBar.setValue(stats["completed_nodes"])
        self.ending_counter_label.setText(
            f"{stats["completed_nodes"]} / {stats["total_nodes"]}"
        )


            # Mirror to Tasks screen progress bars too
        self.taskScreenProgressBar.setMaximum(max(stats["total_tasks"], 1))
        self.taskScreenProgressBar.setValue(stats["completed_tasks"])
        self.taskScreen_counter_label.setText(f"{stats['completed_tasks']} / {stats['total_tasks']}")

        self.taskKappaProgressBar.setMaximum(max(stats["kappa_tasks"], 1))
        self.taskKappaProgressBar.setValue(stats["kappa_completed"])
        self.taskScreen_kappa_label.setText(f"{stats['kappa_completed']} / {stats['kappa_tasks']}")

  

        

    def storyChaptersUi(self):
        """Story Chapters screen — progress bar at top, chapter selector on the left,
        node list on the right.  Mirrors the task screen layout but simpler."""
 
        # ── Known chapters.  Add new names here as you create chapter docs in the DB. ──
        self._story_chapter_names = ["Tour", "They are already here.","Accidential Witness","Batya","Blue Fire","Falling Skies","The Labyrinth","The Ticket","The Unheard"]
 
        outer_layout = QVBoxLayout()
        outer_layout.setSpacing(8)
        outer_layout.setContentsMargins(10, 10, 10, 10)
 
        # ── Ending progression bar (top) ──────────────────────────────────────────────
        bar_section = QVBoxLayout()
        bar_label = QLabel("Ending Progression")
        bar_label.setAlignment(Qt.AlignCenter)
 
        self.storyProgressBar = QProgressBar()
        self.storyProgressBar.setRange(0, 1)   # updated once chapters load
        self.storyProgressBar.setValue(0)
        self.storyProgressBar.setTextVisible(False)
        self.storyProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px;
                           background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #8e44ad; border-radius: 4px; }
        """)
        self.story_counter_label = QLabel("0 / 0")
        self.story_counter_label.setAlignment(Qt.AlignCenter)
 
        bar_section.addWidget(bar_label)
        bar_section.addWidget(self.storyProgressBar)
        bar_section.addWidget(self.story_counter_label)
        outer_layout.addLayout(bar_section)
 
        # Sectionioned divider so everything looks nice hopefully 
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("color: #444;")
        outer_layout.addWidget(div)
 
        # Horizontal Chapter select box 
        chapter_bar = QHBoxLayout()
        chapter_bar.setSpacing(6)

        chapter_label = QLabel("Chapter:")
        chapter_label.setStyleSheet("color: #cccccc; font-weight: bold;")
        chapter_bar.addWidget(chapter_label)

        self.chapterButtonGroup = []
        for name in self._story_chapter_names:
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2e2e2e;
                    color: #cccccc;
                    border: 1px solid #444;
                    border-radius: 4px;
                    padding: 4px 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #3a3a3a;
                    color: #ffffff;
                }
                QPushButton:checked {
                    background-color: #8e44ad;
                    color: #ffffff;
                    border: 1px solid #8e44ad;
                }
            """)
            btn.clicked.connect(lambda checked, n=name: self._on_chapter_button_clicked(n))
            chapter_bar.addWidget(btn)
            self.chapterButtonGroup.append(btn)

        chapter_bar.addStretch()

        # Wrap the buttons in a horizontal scroll area
        chapter_scroll_widget = QWidget()
        chapter_scroll_widget.setLayout(chapter_bar)

        chapter_scroll = QScrollArea()
        chapter_scroll.setWidget(chapter_scroll_widget)
        chapter_scroll.setWidgetResizable(True)
        chapter_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        chapter_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        chapter_scroll.setFixedHeight(50)
        chapter_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QWidget {
                background-color: transparent;
            }
        """)

        outer_layout.addWidget(chapter_scroll)

        self.nodeListWidget = QTreeWidget()
        self.nodeListWidget.setColumnCount(3)
        self.nodeListWidget.setHeaderLabels(["Node", "Type", "Status"])
        self.nodeListWidget.setColumnWidth(0, 300)
        self.nodeListWidget.setColumnWidth(1, 110)
        self.nodeListWidget.setColumnWidth(2, 90)
        self.nodeListWidget.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.nodeListWidget.setRootIsDecorated(False)
        
        self.nodeListWidget.setStyleSheet("""
            QTreeWidget {
                background-color: #1a1a1a;
                color: #cccccc;
                border: 1px solid #444;
                font-size: 12px;
            }
            QTreeWidget::item {
                padding: 5px;
                border-bottom: 1px solid #2e2e2e;
            }
            QTreeWidget::item:selected {
                background-color: #8e44ad;
                color: #ffffff;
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
        self.nodeListWidget.itemDoubleClicked.connect(self._on_node_double_clicked)
        outer_layout.addWidget(self.nodeListWidget)

        self.story_chapters_container.setLayout(outer_layout)

        # Auto-select the first chapter so the screen isn't blank
        if self._story_chapter_names:
            self.chapterButtonGroup[0].setChecked(True)
            self._load_chapter_nodes(self._story_chapter_names[0])
 

 
    # Helpers!
 
    def _on_chapter_button_clicked(self, chapter_name: str):
        # Toggle button visual state — uncheck all others
        for btn in self.chapterButtonGroup:
            btn.setChecked(btn.text() == chapter_name)
        self._load_chapter_nodes(chapter_name)
 
    def _load_chapter_nodes(self, chapter_name: str):
        #Populate the node list and progress bar
        self.nodeListWidget.clear()
 
        chapter = db_manager.get_story_chapter(chapter_name)
        if chapter is None:
            item = QTreeWidgetItem(self.nodeListWidget)
            item.setText(0, "Chapter not found in database.")
            return
 
        objectives = chapter.get("objectives", [])
        total     = len(objectives)
        completed = sum(1 for o in objectives if o.get("completed", False))
 
        # Update progress bar
        self.storyProgressBar.setMaximum(max(total, 1))
        self.storyProgressBar.setValue(completed)
        self.story_counter_label.setText(f"{completed} / {total}")



        for obj in objectives:
            node_id    = obj.get("id")
            node_name  = obj.get("name", f"Node {node_id}")
            node_type  = obj.get("type", "—")
            is_done    = obj.get("completed", False)
            is_visible = obj.get("visible", True)
 
            if is_done:
                status_text  = "Completed"
                name_color   = "#27ae60"
            elif not is_visible:
                status_text  = "Hidden"
                name_color   = "#555555"
            else:
                status_text  = "In Progress"
                name_color   = "#cccccc"
 
            item = QTreeWidgetItem(self.nodeListWidget)
            item.setText(1, node_type)
            item.setText(2, status_text)
            item.setData(0, Qt.UserRole, node_id)           # stash id for double-click
            item.setData(0, Qt.UserRole + 1, chapter_name)  # stash chapter name too
 
            # Name widget with double-click hint (mirrors _makeTaskRow)
            self.nodeListWidget.setItemWidget(item, 0,
                self._make_node_row(node_name, name_color))
 
            # Colour entire row green when done
            if is_done:
                for col in range(3):
                    item.setForeground(col, QColor("#27ae60"))
            elif not is_visible:
                for col in range(3):
                    item.setForeground(col, QColor("#555555"))
 
    def _make_node_row(self, node_name: str, color: str) -> QWidget:
        """Inline widget for column 0 — name + subtle hint label."""
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)
 
        label = QLabel(node_name)
        label.setStyleSheet(f"color: {color};")
 
        hint = QLabel("(double-click to open)")
        hint.setStyleSheet("color: #555; font-size: 10px;")
 
        layout.addWidget(label)
        layout.addStretch()
        layout.addWidget(hint)
        widget.setLayout(layout)
        return widget
 
    def _on_node_double_clicked(self, item, column):
        node_id      = item.data(0, Qt.UserRole)
        chapter_name = item.data(0, Qt.UserRole + 1)
        if node_id is None or chapter_name is None:
            return
 
        dialog = StoryNodeDetailDialog(chapter_name, node_id, parent=self)
        dialog.chapter_updated.connect(self._on_chapter_updated)
        dialog.exec_()
 
    def _on_chapter_updated(self, chapter_name: str):
        """Refresh the node list and progress bar after a node changes."""
        self._load_chapter_nodes(chapter_name)
        self._refresh_story_progress_bar(chapter_name)
        
 
    def _refresh_story_progress_bar(self, chapter_name: str):
        """Recalculate and push the latest node counts to the progress bar."""
        chapter = db_manager.get_story_chapter(chapter_name)
        if chapter is None:
            return
        objectives = chapter.get("objectives", [])
        total     = len(objectives)
        completed = sum(1 for o in objectives if o.get("completed", False))
        self.storyProgressBar.setMaximum(max(total, 1))
        self.storyProgressBar.setValue(completed)
        self.story_counter_label.setText(f"{completed} / {total}")
        self._refresh_dashboard_stats()
        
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
        self.taskScreenProgressBar.setValue(0)
        self.taskScreenProgressBar.setTextVisible(False)
        self.taskScreenProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #c4a456; border-radius: 4px; }
        """)
        self.taskScreen_counter_label = QLabel(f"{self.taskScreenProgressBar.value()} / {self.taskScreenProgressBar.maximum()}")
        self.taskScreen_counter_label.setAlignment(Qt.AlignCenter)
        top_left.addWidget(tasks_label)
        top_left.addWidget(self.taskScreenProgressBar)
        top_left.addWidget(self.taskScreen_counter_label)

        # Top Right — Kappa progress
        top_right = QVBoxLayout()
        kappa_label = QLabel("Kappa Progression")
        kappa_label.setAlignment(Qt.AlignCenter)
        self.taskKappaProgressBar = QProgressBar()
        self.taskKappaProgressBar.setRange(0, 257)
        self.taskKappaProgressBar.setValue(0)
        self.taskKappaProgressBar.setTextVisible(False)
        self.taskKappaProgressBar.setStyleSheet("""
            QProgressBar { border: 2px solid #aaa; border-radius: 4px; background-color: #3a3a3a; height: 20px; }
            QProgressBar::chunk { background-color: #c0392b; border-radius: 4px; }
        """)
        self.taskScreen_kappa_label = QLabel(f"{self.taskKappaProgressBar.value()} / {self.taskKappaProgressBar.maximum()}")
        self.taskScreen_kappa_label.setAlignment(Qt.AlignCenter)
        top_right.addWidget(kappa_label)
        top_right.addWidget(self.taskKappaProgressBar)
        top_right.addWidget(self.taskScreen_kappa_label)
        top_section.addLayout(top_left)
        top_section.addLayout(top_right)

        #Filsters section
        filter_section = QHBoxLayout()
        filter_section.setSpacing(10)

        # Trader filter
        trader_label = QLabel("Trader:")
        self.traderFilter = QComboBox()
        self.traderFilter.addItems([
            "All Traders", "Prapor", "Therapist", "Skier", "Peacekeeper",
            "Mechanic", "Ragman", "Jaeger", "Fence", "Lightkeeper", "Ref"
        ])

        # Map filter
        map_label = QLabel("Map:")
        self.mapFilter = QComboBox()
        self.mapFilter.addItems([
            "All Maps", "Customs", "Factory", "Woods", "Shoreline",
            "Interchange", "Reserve", "The Lab", "Labyrinth", "Lighthouse", "Streets of Tarkov",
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

        # Double click opens the detail dialog
        self.taskListWidget.itemDoubleClicked.connect(self._on_task_double_clicked)
        self.traderFilter.currentIndexChanged.connect(self.applyFilters)
        self.mapFilter.currentIndexChanged.connect(self.applyFilters)
        self.statusFilter.currentIndexChanged.connect(self.applyFilters)
        self.kappaFilter.stateChanged.connect(self.applyFilters)
        self.task_layout.addLayout(top_section)
        self.task_layout.addLayout(filter_section)
        self.task_layout.addWidget(self.taskListWidget)
        self.taks_container.setLayout(self.task_layout)

    # Loading tasks from the databse 
    def _load_tasks_from_db(self):
        """Clear the task tree and repopulate it from tasks_client."""
        self.taskListWidget.clear()
        tasks = db_manager.get_visible_tasks()

        for task in tasks:
            self._add_task_to_tree(task)

    def _add_task_to_tree(self, task: dict):
        task_name = task.get("_id", "Unknown")
        status    = task.get("status", "Locked")
        kappa     = task.get("kappaRequired", False)

        # Derive trader and map from objectives
        trader   = task.get("trader", {}).get("name", "Unknown") if "trader" in task else "—"
        maps_set = set()
        for obj in task.get("objectives", []):
            for m in obj.get("maps", []):
                if m.get("name"):
                    maps_set.add(m["name"])
        map_text = ", ".join(sorted(maps_set)) if maps_set else "N/A"

        parent = QTreeWidgetItem(self.taskListWidget)
        parent.setText(1, trader)
        parent.setText(2, map_text)
        parent.setText(3, status)
        parent.setText(4, task_name)          # hidden column — stable lookup key
        parent.setText(5, str(kappa))

        # Color completed tasks green
        if status == "Completed":
            for col in range(6):
                parent.setForeground(col, QColor("#27ae60"))

        self.taskListWidget.setItemWidget(parent, 0, self._makeTaskRow(task_name, status))

    # Task details and completion menu
    def _on_task_double_clicked(self, item, column):
        
        # Ignore clicks on objective rows


        task_name = item.text(4)   # stored in hidden col 4
        if not task_name:
            task_name = item.text(0)   # fallback

        dialog = TaskDetailDialog(task_name, parent=self)
        dialog.task_updated.connect(self._on_task_updated)
        dialog.exec_()

    #Refresh takss and progress bars on task completion/Progress
    def _on_task_updated(self, task_name: str):
        self._load_tasks_from_db()
        self._refresh_dashboard_stats()


    #FIlter functions 
    def applyFilters(self):
        selected_trader = self.traderFilter.currentText()
        selected_map = self.mapFilter.currentText()
        selected_status = self.statusFilter.currentText()
        kappa_only = self.kappaFilter.isChecked()

        for i in range(self.taskListWidget.topLevelItemCount()):
            item = self.taskListWidget.topLevelItem(i)
            trader       = item.text(1)
            map_name     = item.text(2)
            status       = item.text(3)
            kappa_boolean = item.text(5)
            visible = True

            # Trader filter
            if selected_trader != "All Traders" and trader != selected_trader:
                visible = False

            # Map filter (task may cover multiple maps — check contains)
            if selected_map != "All Maps" and selected_map not in map_name:
                visible = False

            # Status filter
            if selected_status != "All" and status != selected_status:
                visible = False

            # Kappa filter 
            if kappa_only and kappa_boolean != "True":
                visible = False

            item.setHidden(not visible)
        
    #Method for making tasks into items to display
    def _makeTaskRow(self, task_name, status):
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)
        label = QLabel(task_name)

        if status == "Completed":
            label.setStyleSheet("color: #27ae60;")
        else:
            label.setStyleSheet("color: #cccccc;")

        hint = QLabel("(double-click to edit)")
        hint.setStyleSheet("color: #555; font-size: 10px;")
        layout.addWidget(label)
        layout.addStretch()
        layout.addWidget(hint)
        widget.setLayout(layout)
        return widget

    #user profile screen that loads from DB and saves changes back
    def userUi(self):

        TRADERS = db_manager.TRADERS
        ENDINGS = db_manager.ENDINGS
        self.user_layout = QVBoxLayout()
        self.user_layout.setSpacing(10)
        self.user_layout.setContentsMargins(16, 16, 16, 16)
        FIELD_STYLE  = "background-color:#2e2e2e; color:#cccccc; border:1px solid #555; border-radius:3px; padding:3px 6px;"
        LABEL_STYLE  = "color:#cccccc; font-weight:bold;"
        SECTION_STYLE= "color:#c4a456; font-size:13px; font-weight:bold;"

        # Section label
        def section_label(text):
            lbl = QLabel(text)
            lbl.setStyleSheet(SECTION_STYLE)
            return lbl

        # Username saving
        self.user_layout.addWidget(section_label("Character"))
        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Username:"))
        self.userNameEdit = QLineEdit()
        self.userNameEdit.setStyleSheet(FIELD_STYLE)
        self.userNameEdit.setFixedWidth(180)
        row1.addWidget(self.userNameEdit)
        row1.addSpacing(20)

        # Level savuing 
        row1.addWidget(QLabel("Level:"))
        self.userLevelSpin = QSpinBox()
        self.userLevelSpin.setRange(1, 79)
        self.userLevelSpin.setStyleSheet(FIELD_STYLE)
        self.userLevelSpin.setFixedWidth(60)
        row1.addWidget(self.userLevelSpin)
        row1.addSpacing(20)

        # Prestige saving 
        row1.addWidget(QLabel("Prestige:"))
        self.userPrestigeSpin = QSpinBox()
        self.userPrestigeSpin.setRange(0, 6)
        self.userPrestigeSpin.setStyleSheet(FIELD_STYLE)
        self.userPrestigeSpin.setFixedWidth(60)
        row1.addWidget(self.userPrestigeSpin)
        row1.addStretch()
        self.user_layout.addLayout(row1)

        #Faction & Ending saving 
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Faction:"))
        self.userFactionCombo = QComboBox()
        self.userFactionCombo.addItems(["USEC", "BEAR"])
        self.userFactionCombo.setStyleSheet(FIELD_STYLE)
        self.userFactionCombo.setFixedWidth(100)
        row2.addWidget(self.userFactionCombo)
        row2.addSpacing(20)

        row2.addWidget(QLabel("Target Ending:"))
        self.userEndingCombo = QComboBox()
        for k, v in ENDINGS.items():
            self.userEndingCombo.addItem(f"{k} — {v}", k)

        self.userEndingCombo.setStyleSheet(FIELD_STYLE)
        self.userEndingCombo.setFixedWidth(150)
        row2.addWidget(self.userEndingCombo)
        row2.addStretch()
        self.user_layout.addLayout(row2)
        row2.addSpacing(20)
    

        #User Edition saving 
       
        row2.addWidget(QLabel("Game Edition:"))
        self.userEditionCombo = QComboBox()
        self.userEditionCombo.setFixedWidth(160)
        self.userEditionCombo.addItems(["Standard", "Left behind", "Prepare for Escape", "Edge of Darkness", "Unheard", "EOD and Unheard"])
        self.userEditionCombo.setStyleSheet(FIELD_STYLE)
        row2.addWidget(self.userEditionCombo)
        
       
        
        
    

        # Trader loyalty levels 
        self.user_layout.addSpacing(6)
        self.user_layout.addWidget(section_label("Trader Loyalty Levels"))
        trader_grid = QGridLayout()
        trader_grid.setSpacing(8)
        self.traderSpins = {}

        for i, trader in enumerate(TRADERS):
            lbl = QLabel(trader + ":")
            lbl.setStyleSheet(LABEL_STYLE)
            spin = QSpinBox()
            spin.setRange(1, 4)
            spin.setStyleSheet(FIELD_STYLE)
            spin.setFixedWidth(55)
            self.traderSpins[trader] = spin
            col = (i % 4) * 2
            row = i // 4
            trader_grid.addWidget(lbl,  row, col)
            trader_grid.addWidget(spin, row, col + 1)

        self.user_layout.addLayout(trader_grid)

        # Button that actually saves everythinh hopefully.
        self.user_layout.addSpacing(10)
        btn_row = QHBoxLayout()
        self.saveUserBtn = QPushButton("Save Profile")
        self.saveUserBtn.setFixedWidth(140)
        self.saveUserBtn.setStyleSheet("""
            QPushButton {
                background-color: #c4a456; color: #000; font-weight: bold;
                border-radius: 4px; padding: 6px 14px;
            }
            QPushButton:hover { background-color: #d4b466; }
        """)
        self.saveUserBtn.clicked.connect(self._save_user_profile)
        self.userSaveStatus = QLabel("")
        self.userSaveStatus.setStyleSheet("color: #27ae60; font-weight: bold;")
        btn_row.addWidget(self.saveUserBtn)
        btn_row.addWidget(self.userSaveStatus)
        btn_row.addStretch()
        self.user_layout.addLayout(btn_row)
        self.user_layout.addStretch()

        # Luckily I figured out how to make a style sheet! Now I wont have to do nearly as much styling
        for lbl in self.user_container.findChildren(QLabel):
            if not lbl.styleSheet():
                lbl.setStyleSheet(LABEL_STYLE)

        self.user_container.setLayout(self.user_layout)

        # Populate fields from DB
        self._load_user_profile()

    def _update_level_display(self, level: int):
        """Update the sidebar logo and level text to match the given level."""
        BASE = '/Users/home/Downloads/The-Guide-To-Tarkov/The-Guide-To-Tarkov/images/'
        thresholds = [
            (5,  BASE + 'bear_logo_1.webp'),
            (10, BASE + 'lvl_logo_2'),
            (15, BASE + 'lvl_logo_3'),
            (20, BASE + 'lvl_logo_4'),
            (25, BASE + 'lvl_logo_5'),
            (30, BASE + 'lvl_logo_6'),
            (35, BASE + 'lvl_logo_7'),
            (40, BASE + 'lvl_logo_8'),
            (45, BASE + 'lvl_logo_9'),
            (50, BASE + 'lvl_logo_10'),
            (55, BASE + 'lvl_logo_11'),
            (60, BASE + 'lvl_logo_12'),
            (65, BASE + 'lvl_logo_13'),
            (70, BASE + 'lvl_logo_14'),
            (75, BASE + 'lvl_logo_15'),
        ]
        logo_path = BASE + 'lvl_logo_16'   # default: 75+
        for threshold, path in thresholds:
            if level < threshold:
                logo_path = path
                break
        self.lvl_logo_display.setPixmap(QPixmap(logo_path))
        
        user = db_manager.get_user()
        username = user.get("username", 1)
        self.lvl_display.setText(str(username) + " Level: " + str(level))

    def _load_user_profile(self):
        #Read the user doc from mongo and populate every field
        user = db_manager.get_user()
 

        self.userNameEdit.setText(user.get("username", ""))
        self.userLevelSpin.setValue(user.get("level", 1))
        self.userPrestigeSpin.setValue(user.get("prestige", 0))

        faction = user.get("faction", "USEC")
        idx = self.userFactionCombo.findText(faction)
        if idx >= 0:
            self.userFactionCombo.setCurrentIndex(idx)

        edition = user.get("edition", "Standard")
        idx = self.userEditionCombo.findText(edition)
        if idx >= 0:
            self.userEditionCombo.setCurrentIndex(idx)

        ending = user.get("ending", 1)
        for i in range(self.userEndingCombo.count()):
            if self.userEndingCombo.itemData(i) == ending:
                self.userEndingCombo.setCurrentIndex(i)
                break

        traders = user.get("traders", {})
        for trader, spin in self.traderSpins.items():
            spin.setValue(traders.get(trader, 1))

    def _save_user_profile(self):
        #Collect data and write them to Mongo
        traders = {t: spin.value() for t, spin in self.traderSpins.items()}
  
        db_manager.save_user(
            username = self.userNameEdit.text().strip(),
            level    = self.userLevelSpin.value(),
            faction  = self.userFactionCombo.currentText(),
            prestige = self.userPrestigeSpin.value(),
            ending   = self.userEndingCombo.currentData(),
            traders  = traders,
            edition  = self.userEditionCombo.currentText()
        )
        print(str(self.userEditionCombo.currentText()))
        self._update_level_display(self.userLevelSpin.value())
        self.userSaveStatus.setText("Saved ✔")
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(2000, lambda: self.userSaveStatus.setText(""))

    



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
