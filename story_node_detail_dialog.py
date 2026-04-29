from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QWidget, QSpinBox, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QTimer

import db_manager


class StoryNodeDetailDialog(QDialog):

    chapter_updated = pyqtSignal(str)  # emits chapter name on any change

    DIALOG_STYLE = """
        QDialog {
            background-color: #1a1a1a;
            color: #cccccc;
        }
        QLabel {
            color: #cccccc;
        }
        QScrollArea {
            border: none;
            background-color: #1a1a1a;
        }
        QWidget#scroll_contents {
            background-color: #1a1a1a;
        }
        QFrame#node_frame {
            background-color: #242424;
            border: 1px solid #333;
            border-radius: 4px;
        }
        QFrame#node_frame[completed="true"] {
            border: 1px solid #27ae60;
        }
        QSpinBox {
            background-color: #2e2e2e;
            color: #cccccc;
            border: 1px solid #555;
            border-radius: 3px;
            padding: 2px 4px;
            min-width: 60px;
        }
        QPushButton#complete_btn {
            background-color: #c4a456;
            color: #000000;
            font-weight: bold;
            border-radius: 4px;
            padding: 6px 18px;
        }
        QPushButton#complete_btn:hover {
            background-color: #d4b466;
        }
        QPushButton#complete_btn:disabled {
            background-color: #555;
            color: #888;
        }
        QPushButton#reset_btn {
            background-color: #8b3a3a;
            color: #ffffff;
            font-weight: bold;
            border-radius: 4px;
            padding: 6px 18px;
        }
        QPushButton#reset_btn:hover {
            background-color: #a04444;
        }
        QPushButton#reset_btn:disabled {
            background-color: #555;
            color: #888;
        }
        QPushButton#close_btn {
            background-color: #3a3a3a;
            color: #cccccc;
            border-radius: 4px;
            padding: 6px 18px;
        }
        QPushButton#close_btn:hover {
            background-color: #4a4a4a;
        }
        QPushButton#save_btn {
            background-color: #2980b9;
            color: #ffffff;
            font-weight: bold;
            border-radius: 4px;
            padding: 6px 18px;
        }
        QPushButton#save_btn:hover {
            background-color: #3498db;
        }
        QPushButton#save_btn:disabled {
            background-color: #555;
            color: #888;
        }
    """

    def __init__(self, chapter_name: str, node_id: int, parent=None):
        """
        chapter_name : the story chapter's 'name' field in the DB
        node_id      : the integer 'id' of the specific node to display
        """
        super().__init__(parent)
        self.chapter_name = chapter_name
        self.node_id = node_id
        self.spinbox: QSpinBox | None = None  # only set when node has a count

        self.setStyleSheet(self.DIALOG_STYLE)
        self.setMinimumWidth(520)
        self.setWindowTitle("Story Node Details")
        self.setModal(True)

        # Pull the full chapter doc and locate the specific node
        self._chapter = db_manager.get_story_chapter(chapter_name)
        if self._chapter is None:
            QLabel("Chapter not found.", self).setGeometry(10, 10, 300, 30)
            return

        self._node = self._find_node(node_id)
        if self._node is None:
            QLabel(f"Node {node_id} not found.", self).setGeometry(10, 10, 300, 30)
            return

        self._build_ui()

    # helpers (I need to acutall=y remember to make more of these ...)

    def _find_node(self, node_id: int) -> dict | None:
        for obj in self._chapter.get("objectives", []):
            if obj.get("id") == node_id:
                return obj
        return None

    def _refresh_chapter(self):
        """Re-fetch chapter and node from DB so state is always current."""
        self._chapter = db_manager.get_story_chapter(self.chapter_name)
        if self._chapter:
            self._node = self._find_node(self.node_id)

    #Build the actual pop up ui 

    def _build_ui(self):
        chapter = self._chapter
        node    = self._node

        completed   = node.get("completed", False)
        visible     = node.get("visible", True)
        node_name   = node.get("name", f"Node {self.node_id}")
        description = node.get("Discription") or node.get("description") or "—"
        node_type   = node.get("type", "")
        optional    = node.get("optional", False)
        warning     = node.get("warning_message")
        maps        = node.get("maps", [])
        target      = node.get("count")
        current     = node.get("current_count", 0)

        root_layout = QVBoxLayout(self)
        root_layout.setSpacing(10)
        root_layout.setContentsMargins(14, 14, 14, 14)

        # Chapter label
        chapter_label = QLabel(f"Chapter: {chapter.get('name', self.chapter_name)}")
        chapter_label.setStyleSheet("color: #888; font-size: 11px;")
        root_layout.addWidget(chapter_label)

        # Node title
        title_font = QFont()
        title_font.setPointSize(13)
        title_font.setBold(True)

        title = QLabel(f"{self.node_id}. {node_name}")
        title.setFont(title_font)
        title.setWordWrap(True)
        title.setStyleSheet("color: #c4a456;")
        root_layout.addWidget(title)

        # Status row
        status_text  = "Completed" if completed else ("Hidden" if not visible else "In Progress")
        status_color = "#27ae60" if completed else ("#888" if not visible else "#cccccc")
        status_label = QLabel(f"Status: {status_text}")
        status_label.setStyleSheet(f"color: {status_color}; font-weight: bold;")
        root_layout.addWidget(status_label)

        # Optional badge
        if optional:
            opt_label = QLabel("⚑ Optional")
            opt_label.setStyleSheet("color: #8888cc; font-weight: bold;")
            root_layout.addWidget(opt_label)

        # Warning message
        if warning and warning != "null":
            warn_label = QLabel(f"⚠ {warning}")
            warn_label.setWordWrap(True)
            warn_label.setStyleSheet(
                "color: #e67e22; font-weight: bold;"
                " background-color: #2c1f0a;"
                " border-radius: 4px; padding: 4px 6px;"
            )
            root_layout.addWidget(warn_label)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #444;")
        root_layout.addWidget(line)

        # Sets up the card layout for the node. 
        card = QFrame()
        card.setObjectName("node_frame")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(10, 8, 10, 8)
        card_layout.setSpacing(6)

        # Description
        desc_label = QLabel(description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(
            "color: #27ae60;" if completed else "color: #cccccc;"
        )
        card_layout.addWidget(desc_label)

        if node_type:
            type_label = QLabel(f"Type: {node_type}")
            type_label.setStyleSheet("color: #888; font-size: 11px;")
            card_layout.addWidget(type_label)

        map_names = []
        for m in maps:
            if isinstance(m, dict):
                name = m.get("name", "")
                if name:
                    map_names.append(name)
            elif isinstance(m, str) and m:
                map_names.append(m)

        if map_names:
            maps_label = QLabel("Maps: " + ", ".join(map_names))
            maps_label.setStyleSheet("color: #888; font-size: 11px;")
            card_layout.addWidget(maps_label)

        # Count progress spinbox
        if target is not None:
            count_row = QHBoxLayout()
            count_row.setContentsMargins(0, 2, 0, 0)

            self.spinbox = QSpinBox()
            self.spinbox.setRange(0, int(target))
            self.spinbox.setValue(int(current))
            self.spinbox.setEnabled(not completed)

            of_label = QLabel(f"/ {int(target)}")
            of_label.setStyleSheet("color: #888;")

            count_row.addWidget(QLabel("Progress:"))
            count_row.addWidget(self.spinbox)
            count_row.addWidget(of_label)
            count_row.addStretch()
            card_layout.addLayout(count_row)

        root_layout.addWidget(card)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.complete_btn = QPushButton("Complete Node")
        self.complete_btn.setObjectName("complete_btn")
        self.complete_btn.clicked.connect(self._complete_node)
        self.complete_btn.setEnabled(not completed and visible)
        if not visible:
            self.complete_btn.setToolTip("This node is not yet visible / unlocked.")

        self.reset_btn = QPushButton("Reset Node")
        self.reset_btn.setObjectName("reset_btn")
        self.reset_btn.clicked.connect(self._reset_node)
        self.reset_btn.setEnabled(completed)

        # Save Progress 
        self.save_btn = None
        if target is not None:
            self.save_btn = QPushButton("Save Progress")
            self.save_btn.setObjectName("save_btn")
            self.save_btn.setEnabled(not completed)
            self.save_btn.clicked.connect(self._save_progress)
            btn_row.addWidget(self.save_btn)

        close_btn = QPushButton("Close")
        close_btn.setObjectName("close_btn")
        close_btn.clicked.connect(self.accept)

        btn_row.addWidget(self.complete_btn)
        btn_row.addWidget(self.reset_btn)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)

        root_layout.addLayout(btn_row)       

    
    def _save_progress(self):
        if self.spinbox is None:
            return
        
        current_value = self.spinbox.value()
        success = db_manager.save_story_node_progress(self.chapter_name, self.node_id, current_value)

        
        if success:
            self.chapter_updated.emit(self.chapter_name)
            
  
        # Visual feedback regardless of success
        original_text = self.save_btn.text()
        self.save_btn.setText("Saved ✔")
        QTimer.singleShot(1500, lambda: self.save_btn.setText(original_text))

    def _complete_node(self):
        
        #marks trhe node as complete in the db and if there are spinboxes sets them to their max 
        success = db_manager.complete_story_chapter_node(
            self.chapter_name, str(self.node_id)
        )
        if success:
            self.complete_btn.setEnabled(False)
            self.complete_btn.setText("Completed ✔")
            self.reset_btn.setEnabled(True)

            # Sync spinbox to max if it is there 
            if self.spinbox is not None:
                self.spinbox.setValue(self.spinbox.maximum())
                self.spinbox.setEnabled(False)


            self.chapter_updated.emit(self.chapter_name)
        

    def _reset_node(self):
        #resets the node in the DB along with the values of the spinbox 
        success = db_manager.reset_story_chapter_node(
            self.chapter_name, str(self.node_id)
        )
        if success:
            self.reset_btn.setEnabled(False)
            self.reset_btn.setText("Reset ✔")
            self.complete_btn.setEnabled(True)
            self.complete_btn.setText("Complete Node")

            # Reset spinbox to 0 if they exist 
            if self.spinbox is not None:
                self.spinbox.setValue(0)
                self.spinbox.setEnabled(True)

            self.chapter_updated.emit(self.chapter_name)

            # Restore button label after a moment
            QTimer.singleShot(1500, lambda: self.reset_btn.setText("Reset Node"))