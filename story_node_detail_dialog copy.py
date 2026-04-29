
# Just copied over the task version will update.
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QWidget, QSpinBox, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor

import db_manager


class TaskDetailDialog(QDialog):


    task_updated = pyqtSignal(str)

    # Lets Go a damned stylesheet and now i dont have to style things individually 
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
        QFrame#obj_frame {
            background-color: #242424;
            border: 1px solid #333;
            border-radius: 4px;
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
        }
        QPushButton#reset_btn {
            background-color: #c4a456;
            color: #000000;
            font-weight: bold;
            border-radius: 4px;
            padding: 6px 18px;
        }
        QPushButton#reset_btn:hover {
            background-color: #d4b466;
        }
        QPushButton#reset_btn:disabled {
            background-color: #555;
            color: #888;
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
        QPushButton#close_btn {
            background-color: #3a3a3a;
            color: #cccccc;
            border-radius: 4px;
            padding: 6px 18px;
        }
        QPushButton#close_btn:hover {
            background-color: #4a4a4a;
        }
    """

    def __init__(self, task_name: str, parent=None):
        super().__init__(parent)
        self.task_name = task_name
        self.spinboxes: dict[str, QSpinBox] = {}   # objective_id → spinbox

        self.setStyleSheet(self.DIALOG_STYLE)
        self.setMinimumWidth(520)
        self.setWindowTitle("Task Details")
        self.setModal(True)

        self._task = db_manager.get_task(task_name)
        if self._task is None:
            # Fallback
            QLabel("Task not found.", self).setGeometry(10, 10, 300, 30)
            return

        self._build_ui()

    # UI construction for the task completion window 

    def _build_ui(self):
        task   = self._task
        status = task.get("status", "Unknown")

        root_layout = QVBoxLayout(self)
        root_layout.setSpacing(10)
        root_layout.setContentsMargins(14, 14, 14, 14)

        #Headr
        title_font = QFont()
        title_font.setPointSize(13)
        title_font.setBold(True)

        title = QLabel(task["_id"])
        title.setFont(title_font)
        title.setWordWrap(True)
        title.setStyleSheet("color: #c4a456;")
        root_layout.addWidget(title)

        # Status pill
        status_label = QLabel(f"Status: {status}")
        status_label.setStyleSheet(
            f"color: {'#27ae60' if status == 'Completed' else '#cccccc'};"
            " font-weight: bold;"
        )
        root_layout.addWidget(status_label)

        kappa_text = "✔ Kappa Required" if task.get("kappaRequired") else ""
        if kappa_text:
            kappa_label = QLabel(kappa_text)
            kappa_label.setStyleSheet("color: #c0392b; font-weight: bold;")
            root_layout.addWidget(kappa_label)

        # Prerequisites
        prereqs = task.get("prerequisite_names", [])
        if prereqs:
            prereq_header = QLabel("Prerequisites:")
            prereq_header.setStyleSheet("color: #888; font-size: 11px; font-weight: bold;")
            root_layout.addWidget(prereq_header)
            for prereq_name in prereqs:
                prereq_task = db_manager.get_task(prereq_name)
                prereq_status = prereq_task.get("status", "Unknown") if prereq_task else "Unknown"
                icon = "✔" if prereq_status == "Completed" else "✘"
                color = "#27ae60" if prereq_status == "Completed" else "#c0392b"
                lbl = QLabel(f"  {icon}  {prereq_name}")
                lbl.setStyleSheet(f"color: {color}; font-size: 11px;")
                root_layout.addWidget(lbl)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #444;")
        root_layout.addWidget(line)

        # Objectives display and edit layout
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(380)

        scroll_contents = QWidget()
        scroll_contents.setObjectName("scroll_contents")
        scroll_layout = QVBoxLayout(scroll_contents)
        scroll_layout.setSpacing(8)
        scroll_layout.setContentsMargins(4, 4, 4, 4)

        objectives = task.get("objectives", [])
        if not objectives:
            scroll_layout.addWidget(QLabel("No objectives found."))
        else:
            for obj in objectives:
                scroll_layout.addWidget(self._make_objective_widget(obj, status))

        scroll_layout.addStretch()
        scroll.setWidget(scroll_contents)
        root_layout.addWidget(scroll)

        # Save and Mark Complete and Reset Buttons 
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.save_btn = QPushButton("Save Progress")
        self.save_btn.setObjectName("save_btn")
        self.save_btn.clicked.connect(self._save_progress)

        self.complete_btn = QPushButton("Mark Complete")
        self.complete_btn.setObjectName("complete_btn")
        self.complete_btn.clicked.connect(self._mark_complete)

        self.reset_btn = QPushButton("Reset Task")
        self.reset_btn.setObjectName("reset_btn")
        self.reset_btn.clicked.connect(self._reset_task)
        self.reset_btn.setEnabled(True)
    
       


        # Disable if already completed OR if prerequisites aren't all done yet
        prereqs_met = all(
            (db_manager.get_task(p) or {}).get("status") == "Completed"
            for p in task.get("prerequisite_names", [])
        )
        self.complete_btn.setEnabled(status not in ("Completed", "Locked") and prereqs_met)
        if status == "Locked":
            self.complete_btn.setToolTip("Complete all prerequisite tasks first.")

        close_btn = QPushButton("Close")
        close_btn.setObjectName("close_btn")
        close_btn.clicked.connect(self.accept)

        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.complete_btn)
        btn_row.addWidget(self.reset_btn)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)

        root_layout.addLayout(btn_row)

    def _make_objective_widget(self, obj: dict, task_status: str) -> QFrame:
        #Build a single objective row inside a styled frame
        frame = QFrame()
        frame.setObjectName("obj_frame")
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)

        # Description
        desc = obj.get("description") or obj.get("type", "—")
        desc_label = QLabel(desc)
        desc_label.setWordWrap(True)

        completed = obj.get("completed", False)
        if completed:
            desc_label.setStyleSheet("color: #27ae60;")
        else:
            desc_label.setStyleSheet("color: #cccccc;")

        layout.addWidget(desc_label)

        # Typebadge
        obj_type = obj.get("type", "")
        if obj_type:
            type_label = QLabel(f"Type: {obj_type}")
            type_label.setStyleSheet("color: #888; font-size: 11px;")
            layout.addWidget(type_label)

        # Maps
        maps = [m["name"] for m in obj.get("maps", []) if m.get("name")]
        if maps:
            maps_label = QLabel("Maps: " + ", ".join(maps))
            maps_label.setStyleSheet("color: #888; font-size: 11px;")
            layout.addWidget(maps_label)

        # Count progress spinbox (only for objectives with a target count)
        target = obj.get("count")
        obj_id  = obj.get("id")

        if target is not None and obj_id:
            count_row = QHBoxLayout()
            count_row.setContentsMargins(0, 2, 0, 0)

            current = obj.get("current_count", 0)

            spin = QSpinBox()
            spin.setRange(0, int(target))
            spin.setValue(int(current))
            spin.setEnabled(task_status != "Completed")
            self.spinboxes[obj_id] = spin

            of_label = QLabel(f"/ {int(target)}")
            of_label.setStyleSheet("color: #888;")

            count_row.addWidget(QLabel("Progress:"))
            count_row.addWidget(spin)
            count_row.addWidget(of_label)
            count_row.addStretch()
            layout.addLayout(count_row)

        return frame

    #Slotds

    def _save_progress(self):
        # SAves the sinbox value to the DB 
        any_saved = False
        for obj_id, spinbox in self.spinboxes.items():
            success = db_manager.update_objective_progress(
                self.task_name, obj_id, spinbox.value()
            )
            if success:
                any_saved = True

        if any_saved:
            self.task_updated.emit(self.task_name)

        # Visual feedback on the save button
        original_text = self.save_btn.text()
        self.save_btn.setText("Saved ✔")
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(1500, lambda: self.save_btn.setText(original_text))

    def _mark_complete(self):
        #Marks task as completed saves it to the DB and disables the buttons 
        success = db_manager.complete_task(self.task_name)
        if success:
            self.complete_btn.setEnabled(False)
            self.complete_btn.setText("Completed ✔")
            # Set all spinboxes to their maximum
            task = db_manager.get_task(self.task_name)
            if task:
                for obj in task.get("objectives", []):
                    obj_id = obj.get("id")
                    if obj_id and obj_id in self.spinboxes:
                        sb = self.spinboxes[obj_id]
                        sb.setValue(sb.maximum())
                        sb.setEnabled(False)
            self._save_progress()
            self.task_updated.emit(self.task_name)
            self.reset_btn.setEnabled(True)

    def _reset_task(self):
        #Marks task as completed saves it to the DB and disables the buttons 
        success = db_manager.reset_task(self.task_name)
        if success:
            print("test")
            self.reset_btn.setEnabled(False)
            self.reset_btn.setText("Reset X")
            # Set all spinboxes to their minimum
            task = db_manager.get_task(self.task_name)
            
           
            for obj in task.get("objectives", []):
               obj_id = obj.get("id")
               if obj_id and obj_id in self.spinboxes:
                  sb = self.spinboxes[obj_id]
                  sb.setValue(sb.minimum())
                  sb.setEnabled(False)
        self._save_progress()
        self.task_updated.emit(self.task_name)