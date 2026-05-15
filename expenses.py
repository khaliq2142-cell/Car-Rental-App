from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit, 
                             QDialog, QComboBox, QDateEdit, QMessageBox, QHeaderView, QFrame, QAbstractItemView)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QColor, QFont
import database
import auth
import style_manager
from datetime import datetime

class ExpenseDialog(QDialog):
    def __init__(self, parent=None, expense_data=None):
        super().__init__(parent)
        self.setWindowTitle("Review Expense Record" if expense_data else "Log New Expense - Financials")
        self.expense_data = expense_data
        self.setMinimumWidth(500); self.setModal(True)
        
        main_layout = QVBoxLayout(self); style_manager.set_modern_layout(main_layout)
        # Header
        head = QLabel("FINANCIAL EXPENSE RECORD")
        head.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {style_manager.COLOR_DANGER};")
        main_layout.addWidget(head)

        card = QFrame(); card.setObjectName("card"); card.setStyleSheet(style_manager.CARD_STYLE); style_manager.apply_shadow(card)
        form_layout = QVBoxLayout(card); form_layout.setContentsMargins(30,30,30,30); form_layout.setSpacing(15)
        
        self.title_in = QLineEdit(); self.desc_in = QLineEdit(); self.amt_in = QLineEdit()
        self.date_in = QDateEdit(QDate.currentDate()); self.date_in.setCalendarPopup(True)
        self.cat_in = QComboBox(); self.cat_in.addItems(["Fuel", "Maintenance", "Salary", "Commission", "Utilities", "Other"])
        self.car_in = QComboBox(); self.car_in.addItem("General Company Expense", None)
        self.cars = database.get_all_cars()
        for car in self.cars: self.car_in.addItem(f"{car[1]} ({car[3]})", car[0])
        
        # ── REAL-TIME FORMATTING ──────────────────────────────────────────────
        self.title_in.textChanged.connect(lambda: self._fmt_live(self.title_in, style_manager.format_name))

        for lbl, w in [("ENTRY TITLE *", self.title_in), ("CATEGORY *", self.cat_in), 
                       ("EXPENSE DATE *", self.date_in), ("AMOUNT (RS.) *", self.amt_in), 
                       ("DESCRIPTION", self.desc_in), ("RELATED VEHICLE", self.car_in)]:
            form_layout.addWidget(style_manager.create_form_row(lbl, w))
            
        role = auth.get_current_role()
        if self.expense_data:
            self.title_in.setText(self.expense_data[1]); self.desc_in.setText(self.expense_data[2])
            self.amt_in.setText(str(self.expense_data[3]))
            self.date_in.setDate(QDate.fromString(self.expense_data[4], Qt.ISODate))
            self.cat_in.setCurrentText(self.expense_data[6])
            if role != 'Admin':
                self.amt_in.setReadOnly(True); self.amt_in.setStyleSheet("background-color: #F3F4F6; color: #9CA3AF;")
                self.date_in.setEnabled(False); self.cat_in.setEnabled(False)
                head.setText("EXPENSE RECORD (LOCKED)")
            cid = self.expense_data[5]
            if cid:
                for i in range(self.car_in.count()):
                    if self.car_in.itemData(i) == cid: self.car_in.setCurrentIndex(i); break

        btn_lay = QHBoxLayout(); btn_lay.addStretch()
        self.save_btn = QPushButton("💸 UPDATE RECORD" if self.expense_data else "💸 CONFIRM EXPENSE")
        self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.save_btn.clicked.connect(self.save)
        if self.expense_data and role != 'Admin':
            self.save_btn.setText("Close Record"); self.save_btn.clicked.disconnect(); self.save_btn.clicked.connect(self.accept)
        btn_lay.addWidget(self.save_btn); form_layout.addLayout(btn_lay); main_layout.addWidget(card)

    def _fmt_live(self, widget, func):
        cur = widget.cursorPosition(); orig = widget.text(); fmt = func(orig)
        if fmt != orig: widget.setText(fmt); widget.setCursorPosition(cur)

    def save(self):
        t = style_manager.format_name(self.title_in.text())
        a = self.amt_in.text().strip(); d = style_manager.clean_text(self.desc_in.text())
        if not t or not a: return
        try:
            val = float(a); dt = self.date_in.date().toString(Qt.ISODate); cat = self.cat_in.currentText(); car_id = self.car_in.itemData(self.car_in.currentIndex())
            if self.expense_data:
                database.execute_query("UPDATE expenses SET title=?, description=?, amount=?, date=?, car_id=?, category=? WHERE id=?", (t, d, val, dt, car_id, cat, self.expense_data[0]), commit=True)
            else:
                database.execute_query("INSERT INTO expenses (title, description, amount, date, car_id, category) VALUES (?,?,?,?,?,?)", (t, d, val, dt, car_id, cat), commit=True)
            self.accept()
        except: QMessageBox.error(self, "Validation", "Invalid expense data.")

class ExpensesTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self); style_manager.set_modern_layout(layout)
        header = QHBoxLayout(); title = QLabel("💸 Expense Ledger Hub"); title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title); header.addStretch()
        self.add_btn = QPushButton("+ New Expense Log"); self.add_btn.setStyleSheet(style_manager.BTN_DANGER); self.add_btn.clicked.connect(self.add_e)
        header.addWidget(self.add_btn); layout.addLayout(header)
        
        sh = QFrame(); sh.setObjectName("card"); sh.setStyleSheet(style_manager.CARD_STYLE); s_lay = QHBoxLayout(sh); self.sq = QLineEdit(); self.sq.setPlaceholderText("Filter current logs..."); self.sq.textChanged.connect(self.load_data)
        self.cat_f = QComboBox(); self.cat_f.addItems(["ALL CATEGORIES", "Fuel", "Maintenance", "Salary", "Commission", "Utilities", "Other"]); self.cat_f.currentTextChanged.connect(self.load_data)
        s_lay.addWidget(QLabel("🔍")); s_lay.addWidget(self.sq, 1); s_lay.addWidget(QLabel("📂")); s_lay.addWidget(self.cat_f, 1); layout.addWidget(sh)
        
        self.table = QTableWidget(); self.table.setStyleSheet(style_manager.TABLE_STYLE); self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Expense Title", "Description", "Amount (Rs)", "Date", "Category"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table)
        
        bt_lay = QHBoxLayout()
        self.ed = QPushButton("📝 Review Entry"); self.ed.setStyleSheet(style_manager.BTN_SECONDARY); self.ed.clicked.connect(self.edit_e)
        self.dl = QPushButton("🗑️ Void Entry"); self.dl.setStyleSheet(style_manager.BTN_DANGER); self.dl.clicked.connect(self.del_e)
        if auth.get_current_role() != 'Admin': self.dl.setEnabled(False)
        bt_lay.addWidget(self.ed); bt_lay.addStretch(); bt_lay.addWidget(self.dl); layout.addLayout(bt_lay); self.load_data()

    def add_e(self):
        if ExpenseDialog(self).exec_(): self.load_data()

    def edit_e(self):
        sel = self.table.selectedItems()
        if not sel: return
        eid = int(self.table.item(sel[0].row(), 0).text()); res = database.execute_query("SELECT * FROM expenses WHERE id=?", (eid,))[0]
        if ExpenseDialog(self, res).exec_(): self.load_data()

    def del_e(self):
        sel = self.table.selectedItems()
        if not sel: return
        eid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, "Void", "Revoke expense permanently?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            database.execute_query("DELETE FROM expenses WHERE id=?", (eid,), commit=True); self.load_data()

    def load_data(self):
        q = f"%{self.sq.text().strip()}%"; cat = self.cat_f.currentText()
        if cat == "ALL CATEGORIES":
            data = database.execute_query("SELECT id, title, description, amount, date, category FROM expenses WHERE title LIKE ? OR description LIKE ? OR category LIKE ? ORDER BY date DESC", (q, q, q))
        else:
            data = database.execute_query("SELECT id, title, description, amount, date, category FROM expenses WHERE (title LIKE ? OR description LIKE ?) AND category = ? ORDER BY date DESC", (q, q, cat))
        self.table.setRowCount(len(data))
        for r, row in enumerate(data):
            for i in range(6):
                val = row[i]; item = QTableWidgetItem(str(val))
                if i == 3: item.setForeground(Qt.red); item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                self.table.setItem(r, i, item)
