"""
style_manager.py – Premium Design System & Data Normalization Engine
Implements Section 1-10 of Global Data Formatting Requirements.
"""

from PyQt5.QtWidgets import (QGraphicsDropShadowEffect, QGraphicsOpacityEffect, 
                             QWidget, QLayout, QVBoxLayout, QLabel, QFrame)
from PyQt5.QtCore import (Qt, QPropertyAnimation, QEasingCurve, 
                           QPoint, QParallelAnimationGroup)
from PyQt5.QtGui import QColor
import re

# ── Color Palette (Modern & Premium) ──────────────────────────────────────────
COLOR_WHITE        = "#FFFFFF"
COLOR_BG           = "#F4F7FE"
COLOR_SIDEBAR      = "#111827"
COLOR_TEXT         = "#1F2937"
COLOR_TEXT_MUTED   = "#6B7280"

COLOR_PRIMARY      = "#4F46E5"
COLOR_GRADIENT_S   = "#6366F1"
COLOR_GRADIENT_E   = "#4F46E5"

COLOR_SUCCESS      = "#10B981"
COLOR_DANGER       = "#EF4444"
COLOR_WARNING      = "#F59E0B"
COLOR_PURPLE       = "#8B5CF6"

COLOR_CARD_BG      = "#FFFFFF"
COLOR_BORDER       = "#E5E7EB"
COLOR_FIELD_BG     = "#F9FAFB"
COLOR_FIELD_BORDER = "#D1D5DB"

# ── Formatting Helpers (Section 2, 3, 4, 5, 6) ─────────────────────────────────
def format_name(text):
    """
    Requested Name Rule:
    - User manually enters the space.
    - System capitalizes the letter immediately FOLLOWING any space.
    - Remaining letters in the word are made lowercase.
    - (System does NOT auto-insert spaces between prefixes).
    """
    if not text: return ""
    # Note: .split() handles existing spaces. 
    # Capitalize results in "Abdul Khaliq" if input was "abdul khaliq" or "ABDUL KHALIQ"
    words = text.split()
    if not words: return text # Preserve trailing spaces if user is still typing them
    
    formatted = " ".join([w.capitalize() for w in words])
    
    # Preserve trailing space if the user just pressed it
    if text.endswith(" "):
        return formatted + " "
    return formatted

def format_cnic(text):
    """XXXXX-XXXXXXX-X (13 digits)"""
    nums = "".join(filter(str.isdigit, text))
    if len(nums) > 13: nums = nums[:13]
    res = ""
    for i, char in enumerate(nums):
        if i == 5 or i == 12: res += "-"
        res += char
    return res

def format_phone(text):
    """03XX-XXXXXXX (11 digits)"""
    nums = "".join(filter(str.isdigit, text))
    if len(nums) > 11: nums = nums[:11]
    res = ""
    for i, char in enumerate(nums):
        if i == 4: res += "-"
        res += char
    return res

def format_plate(text):
    """leu-123 -> LEU-123 (Uppercase + Trim)"""
    if not text: return ""
    return " ".join(text.split()).upper()

def clean_text(text):
    """Trim and normalize spaces"""
    if not text: return ""
    return " ".join(text.split())

# ── Global Stylesheet ─────────────────────────────────────────────────────────
GLOBAL_STYLE = f"""
    QMainWindow, QDialog {{
        background-color: {COLOR_BG};
    }}
    QWidget {{
        font-family: "Segoe UI", "Inter", sans-serif;
        font-size: 15px;
        color: {COLOR_TEXT};
    }}
    
    QLabel {{
        background: transparent;
    }}
    
    QScrollBar:vertical {{
        border: none;
        background: transparent;
        width: 8px;
    }}
    QScrollBar::handle:vertical {{
        background: #D1D5DB;
        min-height: 30px;
        border-radius: 4px;
    }}
    
    QLineEdit, QComboBox, QDateEdit, QTextEdit {{
        background-color: {COLOR_WHITE};
        border: 1px solid {COLOR_FIELD_BORDER};
        border-radius: 10px;
        padding: 12px 16px;
    }}
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{
        border: 2px solid {COLOR_PRIMARY};
    }}
"""

CATEGORY_HEADER_STYLE = """
    QLabel#category_header {
        color: #9CA3AF;
        font-size: 11px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        padding-left: 28px;
        margin-top: 24px;
        margin-bottom: 10px;
        background: transparent;
    }
"""

SIDEBAR_STYLE = f"""
    QWidget#sidebar_container {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {COLOR_SIDEBAR}, stop:1 #0F172A);
    }}
    QLabel#brand_lbl {{
        color: white; font-size: 22px; font-weight: 900;
    }}
    QListWidget#nav_list {{
        background: transparent; border: none; padding: 10px 0px; outline: none;
    }}
    QListWidget#nav_list::item {{
        padding: 12px 28px; color: #9CA3AF; margin: 4px 20px; border-radius: 8px; font-size: 14px; font-weight: 600; font-family: 'Inter', sans-serif;
    }}
    QListWidget#nav_list::item:hover {{
        background: rgba(255, 255, 255, 0.05); color: #FFFFFF;
    }}
    QListWidget#nav_list::item:selected {{
        background: {COLOR_PRIMARY};
        color: white; font-weight: 700;
    }}
    {CATEGORY_HEADER_STYLE}
    QFrame#divider {{
        background-color: rgba(255, 255, 255, 0.08); max-height: 1px; margin: 12px 28px;
    }}
"""

BTN_PRIMARY = f"""
    QPushButton {{ background-color: {COLOR_PRIMARY}; color: white; border-radius: 10px; padding: 12px 28px; font-weight: 600; }}
    QPushButton:hover {{ background-color: #4338CA; }}
"""

BTN_SECONDARY = f"""
    QPushButton {{ background-color: white; color: {COLOR_TEXT}; border: 1px solid {COLOR_BORDER}; border-radius: 10px; padding: 12px 28px; font-weight: 600; }}
    QPushButton:hover {{ background-color: #F9FAFB; }}
"""

BTN_DANGER = f"""
    QPushButton {{ background-color: {COLOR_DANGER}; color: white; border-radius: 10px; padding: 12px 28px; font-weight: 600; }}
    QPushButton:hover {{ background-color: #DC2626; }}
"""

TABLE_STYLE = f"""
    QTableWidget {{ background-color: {COLOR_WHITE}; border: 1px solid {COLOR_BORDER}; border-radius: 16px; gridline-color: transparent; padding: 8px; outline: none; }}
    QTableWidget::item {{ padding: 12px; border-bottom: 1px solid {COLOR_BORDER}; }}
    QHeaderView::section {{ background-color: #F9FAFB; color: {COLOR_TEXT_MUTED}; padding: 12px; border: none; font-weight: 700; font-size: 11px; text-transform: uppercase; }}
"""

CARD_STYLE = f""" QFrame#card {{ background-color: {COLOR_CARD_BG}; border-radius: 16px; border: 1px solid {COLOR_BORDER}; }} """

# ── Utility Functions ─────────────────────────────────────────────────────────
def apply_shadow(widget, blur=30, offset_x=0, offset_y=10, color=QColor(17, 24, 39, 20)):
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur); shadow.setOffset(offset_x, offset_y); shadow.setColor(color); widget.setGraphicsEffect(shadow)

def set_modern_layout(layout: QLayout):
    layout.setContentsMargins(40, 40, 40, 40); layout.setSpacing(25)

def create_form_row(label_text, widget):
    container = QWidget(); row_layout = QVBoxLayout(container); row_layout.setContentsMargins(0, 0, 0, 4); row_layout.setSpacing(10)
    label = QLabel(label_text); label.setStyleSheet(f"font-weight: 600; color: {COLOR_TEXT}; font-size: 14px;")
    row_layout.addWidget(label); row_layout.addWidget(widget); return container

def animate_page_transition(stacked_widget, index):
    new_widget = stacked_widget.widget(index)
    if not new_widget:
        return
    
    stacked_widget.setCurrentIndex(index)
    opacity_effect = QGraphicsOpacityEffect(new_widget)
    new_widget.setGraphicsEffect(opacity_effect)
    
    on_anim = QPropertyAnimation(opacity_effect, b"opacity")
    on_anim.setDuration(450)
    on_anim.setStartValue(0.0)
    on_anim.setEndValue(1.0)
    on_anim.setEasingCurve(QEasingCurve.OutExpo)
    
    sl_anim = QPropertyAnimation(new_widget, b"pos")
    sl_anim.setDuration(450)
    sl_anim.setStartValue(QPoint(0, 30))
    sl_anim.setEndValue(QPoint(0, 0))
    sl_anim.setEasingCurve(QEasingCurve.OutExpo)
    
    group = QParallelAnimationGroup(new_widget)
    group.addAnimation(on_anim)
    group.addAnimation(sl_anim)
    new_widget._anim = group
    
    def cleanup():
        if not new_widget.isHidden():
            new_widget.setGraphicsEffect(None)
            
    group.finished.connect(cleanup)
    group.start()
