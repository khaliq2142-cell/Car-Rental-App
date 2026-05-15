import os
import shutil
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QFileDialog, QMessageBox, QFrame, QGridLayout, 
                             QListWidget, QListWidgetItem, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer
import database
import auth
import style_manager

class BackupRestoreTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)
        
        header = QHBoxLayout()
        title = QLabel("🛡️  System Backup & Recovery")
        title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        grid = QGridLayout()
        grid.setSpacing(20)
        
        # Backup Card
        self.backup_card = QFrame()
        self.backup_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(self.backup_card)
        b_lay = QVBoxLayout(self.backup_card)
        b_lay.setContentsMargins(30, 30, 30, 30)
        
        b_icon = QLabel("📦")
        b_icon.setStyleSheet("font-size: 40px;")
        b_icon.setAlignment(Qt.AlignCenter)
        b_lay.addWidget(b_icon)
        
        b_title = QLabel("Create Backup")
        b_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A1A1A;")
        b_title.setAlignment(Qt.AlignCenter)
        b_lay.addWidget(b_title)
        
        b_desc = QLabel("Securely clone the current database and all uploads to a backup file.")
        b_desc.setStyleSheet("color: #666; font-size: 13px;")
        b_desc.setWordWrap(True)
        b_desc.setAlignment(Qt.AlignCenter)
        b_lay.addWidget(b_desc)
        
        self.run_backup_btn = QPushButton("Start Full Backup")
        self.run_backup_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.run_backup_btn.clicked.connect(self.run_backup)
        b_lay.addSpacing(20)
        b_lay.addWidget(self.run_backup_btn)
        
        # Restore Card
        self.restore_card = QFrame()
        self.restore_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(self.restore_card)
        r_lay = QVBoxLayout(self.restore_card)
        r_lay.setContentsMargins(30, 30, 30, 30)
        
        r_icon = QLabel("🔄")
        r_icon.setStyleSheet("font-size: 40px;")
        r_icon.setAlignment(Qt.AlignCenter)
        r_lay.addWidget(r_icon)
        
        r_title = QLabel("Restore System")
        r_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A1A1A;")
        r_title.setAlignment(Qt.AlignCenter)
        r_lay.addWidget(r_title)
        
        r_desc = QLabel("Overwrite current system state with a previous backup file.")
        r_desc.setStyleSheet("color: #666; font-size: 13px;")
        r_desc.setWordWrap(True)
        r_desc.setAlignment(Qt.AlignCenter)
        r_lay.addWidget(r_desc)
        
        self.run_restore_btn = QPushButton("Restore from File")
        self.run_restore_btn.setStyleSheet(style_manager.BTN_SECONDARY)
        self.run_restore_btn.clicked.connect(self.run_restore)
        r_lay.addSpacing(20)
        r_lay.addWidget(self.run_restore_btn)
        
        grid.addWidget(self.backup_card, 0, 0)
        grid.addWidget(self.restore_card, 0, 1)
        layout.addLayout(grid)
        
        # History Card
        self.hist_card = QFrame()
        self.hist_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(self.hist_card)
        h_lay = QVBoxLayout(self.hist_card)
        h_lay.addWidget(QLabel("<b>Recent Backup History</b>"))
        self.list = QListWidget()
        self.list.setStyleSheet("border: none; background: transparent;")
        h_lay.addWidget(self.list)
        layout.addWidget(self.hist_card, 1)

    def run_backup(self):
        try:
            folder = QFileDialog.getExistingDirectory(self, "Select Backup Destination")
            if not folder: return
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            target = os.path.join(folder, f"alabbas_backup_{ts}.db")
            shutil.copy(database.DB_NAME, target)
            QMessageBox.information(self, "Success", f"Backup created successfully: {os.path.basename(target)}")
            self.list.addItem(f"Backup: {ts}")
        except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def run_restore(self):
        try:
            file, _ = QFileDialog.getOpenFileName(self, "Select Backup File", "", "SQLite (*.db)")
            if not file: return
            reply = QMessageBox.question(self, 'Confirm Restore', 'WARNING: This will overwrite CURRENT data. Continue?', QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                shutil.copy(file, database.DB_NAME)
                QMessageBox.information(self, "Success", "Restore complete. Restart application for changes to take effect.")
        except Exception as e: QMessageBox.critical(self, "Error", str(e))
