import hashlib
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton,
    QMessageBox, QLabel, QHBoxLayout, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect
from PyQt5.QtGui import QFont, QColor, QPalette
import database
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
CURRENT_USER = None  # dict: {id, username, role}


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def login(username: str, password: str) -> bool:
    global CURRENT_USER
    pwd_hash = hash_password(password)
    res = database.execute_query(
        "SELECT id, username, role, must_change_password FROM users WHERE username=? AND password_hash=?",
        (username, pwd_hash)
    )
    if res:
        CURRENT_USER = {
            'id': res[0][0],
            'username': res[0][1],
            'role': res[0][2],
            'must_change_password': bool(res[0][3])
        }
        log_activity("Logged in")
        return True
    return False


def logout():
    global CURRENT_USER
    if CURRENT_USER:
        log_activity("Logged out")
        CURRENT_USER = None


def get_current_user():
    return CURRENT_USER


def get_current_role():
    return CURRENT_USER['role'] if CURRENT_USER else None


def log_activity(action_details: str):
    if not CURRENT_USER:
        return
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        database.execute_query(
            "INSERT INTO activity_logs (user_id, action, timestamp) VALUES (?, ?, ?)",
            (CURRENT_USER['id'], action_details, timestamp),
            commit=True
        )
    except Exception as e:
        print(f"[log_activity] Failed: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# CHANGE PASSWORD DIALOG
# ─────────────────────────────────────────────────────────────────────────────
class ChangePasswordDialog(QDialog):
    """Shown on first login or when user wants to change password."""

    def __init__(self, parent=None, force=False):
        super().__init__(parent)
        self.setWindowTitle("Change Password")
        self.setFixedSize(400, 280)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 20)
        layout.setSpacing(15)

        if force:
            info = QLabel("🔒  First Login Detected\nPlease set a new password before continuing.")
            info.setStyleSheet("color: #e67e22; font-size: 13px; font-weight: bold;")
            info.setAlignment(Qt.AlignCenter)
            layout.addWidget(info)

        form = QFormLayout()
        form.setSpacing(10)

        self.old_pass = QLineEdit()
        self.old_pass.setEchoMode(QLineEdit.Password)
        self.old_pass.setPlaceholderText("Current password")

        self.new_pass = QLineEdit()
        self.new_pass.setEchoMode(QLineEdit.Password)
        self.new_pass.setPlaceholderText("At least 4 characters")

        self.confirm_pass = QLineEdit()
        self.confirm_pass.setEchoMode(QLineEdit.Password)
        self.confirm_pass.setPlaceholderText("Repeat new password")

        form.addRow("Current Password:", self.old_pass)
        form.addRow("New Password:", self.new_pass)
        form.addRow("Confirm Password:", self.confirm_pass)
        layout.addLayout(form)

        btn = QPushButton("Update Password")
        btn.clicked.connect(self.change_password)
        layout.addWidget(btn)

        if force:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

    def change_password(self):
        old = self.old_pass.text()
        new = self.new_pass.text()
        confirm = self.confirm_pass.text()

        if not old or not new or not confirm:
            QMessageBox.warning(self, "Validation", "All fields are required.")
            return
        if len(new) < 4:
            QMessageBox.warning(self, "Validation", "New password must be at least 4 characters.")
            return
        if new != confirm:
            QMessageBox.warning(self, "Validation", "New passwords do not match.")
            return

        # Verify old password
        user = get_current_user()
        if not user:
            return
        old_hash = hash_password(old)
        res = database.execute_query(
            "SELECT id FROM users WHERE id=? AND password_hash=?",
            (user['id'], old_hash)
        )
        if not res:
            QMessageBox.critical(self, "Error", "Current password is incorrect.")
            return

        new_hash = hash_password(new)
        database.execute_query(
            "UPDATE users SET password_hash=?, must_change_password=0 WHERE id=?",
            (new_hash, user['id']),
            commit=True
        )
        log_activity("Changed password")
        QMessageBox.information(self, "Success", "Password changed successfully.")
        self.accept()


# ─────────────────────────────────────────────────────────────────────────────
# LOGIN DIALOG  –  Modern, professional design
# ─────────────────────────────────────────────────────────────────────────────
class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Al Abbas Rent A Car – Login")
        self.setFixedSize(460, 520)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        # ── Main layout ───────────────────────────────────────────────────────
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Top banner ────────────────────────────────────────────────────────
        banner = QFrame()
        banner.setFixedHeight(180)
        banner.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a237e, stop:1 #283593);
            }
        """)
        banner_layout = QVBoxLayout(banner)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_layout.setSpacing(6)

        icon_lbl = QLabel("🚗")
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 48px; background: transparent;")

        biz_lbl = QLabel("Al Abbas Rent A Car")
        biz_lbl.setAlignment(Qt.AlignCenter)
        biz_lbl.setStyleSheet("""
            color: white;
            font-size: 20px;
            font-weight: bold;
            background: transparent;
            letter-spacing: 1px;
        """)

        sub_lbl = QLabel("Management System")
        sub_lbl.setAlignment(Qt.AlignCenter)
        sub_lbl.setStyleSheet("color: #90caf9; font-size: 13px; background: transparent;")

        banner_layout.addWidget(icon_lbl)
        banner_layout.addWidget(biz_lbl)
        banner_layout.addWidget(sub_lbl)
        root.addWidget(banner)

        # ── Card ──────────────────────────────────────────────────────────────
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 0px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(50, 35, 50, 35)
        card_layout.setSpacing(16)

        login_title = QLabel("Sign In to Your Account")
        login_title.setAlignment(Qt.AlignCenter)
        login_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #37474f;")
        card_layout.addWidget(login_title)

        # Username
        lbl_user = QLabel("Username")
        lbl_user.setStyleSheet("font-size: 12px; color: #546e7a; font-weight: bold;")
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Enter your username")
        self.user_input.setFixedHeight(42)
        self.user_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #cfd8dc;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
                background: #f9f9f9;
            }
            QLineEdit:focus {
                border: 2px solid #1565c0;
                background: white;
            }
        """)

        # Password
        lbl_pass = QLabel("Password")
        lbl_pass.setStyleSheet("font-size: 12px; color: #546e7a; font-weight: bold;")
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Enter your password")
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setFixedHeight(42)
        self.pass_input.setStyleSheet(self.user_input.styleSheet())
        self.pass_input.returnPressed.connect(self.attempt_login)

        # Error label
        self.error_lbl = QLabel("")
        self.error_lbl.setAlignment(Qt.AlignCenter)
        self.error_lbl.setStyleSheet("""
            color: #c62828;
            font-size: 13px;
            background: #ffebee;
            border-radius: 4px;
            padding: 6px;
        """)
        self.error_lbl.hide()

        # Login button
        self.login_btn = QPushButton("LOGIN")
        self.login_btn.setFixedHeight(44)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1565c0, stop:1 #283593);
                color: white;
                border-radius: 6px;
                font-size: 15px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1976d2, stop:1 #3949ab);
            }
            QPushButton:pressed {
                background: #0d47a1;
            }
        """)
        self.login_btn.clicked.connect(self.attempt_login)

        card_layout.addWidget(lbl_user)
        card_layout.addWidget(self.user_input)
        card_layout.addWidget(lbl_pass)
        card_layout.addWidget(self.pass_input)
        card_layout.addWidget(self.error_lbl)
        card_layout.addWidget(self.login_btn)

        # Footer hint
        hint = QLabel("Default credentials: admin / admin")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color: #b0bec5; font-size: 11px;")
        card_layout.addWidget(hint)

        root.addWidget(card)

    # ── Login logic ───────────────────────────────────────────────────────────
    def attempt_login(self):
        usr = self.user_input.text().strip()
        pwd = self.pass_input.text()

        if not usr or not pwd:
            self._show_error("Please enter both username and password.")
            return

        self.login_btn.setEnabled(False)
        self.login_btn.setText("Signing in…")

        if login(usr, pwd):
            self.error_lbl.hide()
            self.login_btn.setEnabled(True)
            self.login_btn.setText("LOGIN")
            self.accept()
        else:
            self._show_error("Invalid username or password. Please try again.")
            self.pass_input.clear()
            self.pass_input.setFocus()
            self.login_btn.setEnabled(True)
            self.login_btn.setText("LOGIN")

    def _show_error(self, msg: str):
        self.error_lbl.setText(msg)
        self.error_lbl.show()
