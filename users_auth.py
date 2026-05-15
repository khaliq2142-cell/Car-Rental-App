from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QMessageBox, QDialog, QComboBox, QHeaderView, QFrame)
from PyQt5.QtCore import Qt
import database
import auth
import style_manager
import hashlib

class UserDialog(QDialog):
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit User" if user_data else "Add New User")
        self.user_data = user_data
        self.setMinimumWidth(450)
        
        main_layout = QVBoxLayout(self)
        style_manager.set_modern_layout(main_layout)
        
        form_card = QFrame()
        form_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(form_card)
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(25, 25, 25, 25)
        form_layout.setSpacing(15)
        
        self.user_in = QLineEdit()
        self.pass_in = QLineEdit()
        self.pass_in.setEchoMode(QLineEdit.Password)
        self.role_in = QComboBox()
        self.role_in.addItems(["Admin", "Staff"])
        
        form_layout.addWidget(style_manager.create_form_row("Username *", self.user_in))
        form_layout.addWidget(style_manager.create_form_row("Password *", self.pass_in))
        form_layout.addWidget(style_manager.create_form_row("System Role *", self.role_in))
        
        if self.user_data:
            self.user_in.setText(self.user_data[1])
            self.role_in.setCurrentText(self.user_data[3])
            self.pass_in.setPlaceholderText("(Leave blank to keep current)")

        btn_lay = QHBoxLayout()
        self.save_btn = QPushButton("Save User")
        self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.save_btn.clicked.connect(self.save)
        btn_lay.addStretch()
        btn_lay.addWidget(self.save_btn)
        form_layout.addLayout(btn_lay)
        main_layout.addWidget(form_card)

    def save(self):
        u = self.user_in.text().strip()
        p = self.pass_in.text().strip()
        role = self.role_in.currentText()
        if not u: return
        
        try:
            if self.user_data:
                if p:
                    h = hashlib.sha256(p.encode('utf-8')).hexdigest()
                    database.execute_query("UPDATE users SET username=?, password_hash=?, role=? WHERE id=?", (u, h, role, self.user_data[0]), commit=True)
                else:
                    database.execute_query("UPDATE users SET username=?, role=? WHERE id=?", (u, role, self.user_data[0]), commit=True)
            else:
                if not p: QMessageBox.warning(self, "No Password", "Password is required for new users."); return
                h = hashlib.sha256(p.encode('utf-8')).hexdigest()
                database.execute_query("INSERT INTO users (username, password_hash, role, must_change_password) VALUES (?,?,?,?)", (u, h, role, 1), commit=True)
            self.accept()
        except: QMessageBox.critical(self, "Error", "Username might already exist.")

class UsersTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self); style_manager.set_modern_layout(layout)
        header = QHBoxLayout(); title = QLabel("👥  Management of Personnel"); title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title); header.addStretch()
        self.add_btn = QPushButton("+ New Staff Account")
        self.add_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.add_btn.clicked.connect(self.add_u)
        header.addWidget(self.add_btn); layout.addLayout(header)
        
        self.table = QTableWidget(); self.table.setStyleSheet(style_manager.TABLE_STYLE)
        self.table.setColumnCount(3); self.table.setHorizontalHeaderLabels(["ID", "Username", "Role"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)
        
        self.del_btn = QPushButton("Delete Selected Account")
        self.del_btn.setStyleSheet(style_manager.BTN_DANGER); self.del_btn.clicked.connect(self.del_u)
        layout.addWidget(self.del_btn)
        self.load_data()

    def add_u(self):
        if UserDialog(self).exec_(): self.load_data()

    def del_u(self):
        sel = self.table.selectedItems()
        if not sel: return
        uid = int(self.table.item(sel[0].row(), 0).text())
        if uid == 1: QMessageBox.warning(self, "Access", "Cannot delete master admin."); return
        reply = QMessageBox.question(self, 'Confirm', 'Delete user and all their activity logs?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            # FIX: Delete activity logs FIRST to satisfy FOREIGN KEY constraint
            database.execute_query("DELETE FROM activity_logs WHERE user_id=?", (uid,), commit=True)
            database.execute_query("DELETE FROM users WHERE id=?", (uid,), commit=True)
            self.load_data()

    def load_data(self):
        data = database.execute_query("SELECT id, username, role FROM users")
        self.table.setRowCount(len(data))
        for r, row in enumerate(data):
            for c in range(3):
                self.table.setItem(r, c, QTableWidgetItem(str(row[c])))
