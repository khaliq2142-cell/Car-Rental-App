from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QMessageBox, QDialog, QHeaderView, QFrame, QAbstractItemView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
import database
import auth
import style_manager

class CarDialog(QDialog):
    def __init__(self, parent=None, car_data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Vehicle Profile" if car_data else "Fleet Addition - New Vehicle Entry")
        self.car_data = car_data
        self.setMinimumWidth(500); self.setModal(True)
        
        main_layout = QVBoxLayout(self); style_manager.set_modern_layout(main_layout)
        # Header
        head = QLabel("VEHICLE ASSET REGISTRATION")
        head.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};")
        main_layout.addWidget(head)

        card = QFrame(); card.setObjectName("card"); card.setStyleSheet(style_manager.CARD_STYLE); style_manager.apply_shadow(card)
        form_layout = QVBoxLayout(card); form_layout.setContentsMargins(30,30,30,30); form_layout.setSpacing(15)
        
        self.name_in = QLineEdit(); self.model_in = QLineEdit(); self.plate_in = QLineEdit()
        self.rent_in = QLineEdit()
        
        # ── REAL-TIME FORMATTING ──────────────────────────────────────────────
        self.name_in.textChanged.connect(lambda: self._fmt_live(self.name_in, style_manager.format_name))
        self.plate_in.textChanged.connect(lambda: self._fmt_live(self.plate_in, style_manager.format_plate))
        
        for lbl, w in [("VEHICLE MAKE/NAME *", self.name_in), ("MODEL YEAR *", self.model_in), 
                       ("NUMBER PLATE ID *", self.plate_in), ("DAILY RENT (RS.) *", self.rent_in)]:
            form_layout.addWidget(style_manager.create_form_row(lbl, w))
        
        if self.car_data:
            self.name_in.setText(self.car_data[1]); self.model_in.setText(self.car_data[2])
            self.plate_in.setText(self.car_data[3]); self.rent_in.setText(str(self.car_data[4]))

        btn_lay = QHBoxLayout(); btn_lay.addStretch()
        self.save_btn = QPushButton("🚀 Register Asset"); self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.save_btn.clicked.connect(self.save)
        btn_lay.addWidget(self.save_btn); form_layout.addLayout(btn_lay); main_layout.addWidget(card)

    def _fmt_live(self, widget, func):
        cur = widget.cursorPosition(); orig = widget.text(); fmt = func(orig)
        if fmt != orig: widget.setText(fmt); widget.setCursorPosition(cur)

    def save(self):
        name = style_manager.format_name(self.name_in.text())
        model = style_manager.clean_text(self.model_in.text())
        plate = style_manager.format_plate(self.plate_in.text())
        rent = self.rent_in.text().strip()
        
        if not name or not model or not plate or not rent:
            QMessageBox.warning(self, "Validation", "Fill all mandatory (*) fields."); return
        try:
            r_val = float(rent)
            if self.car_data:
                database.execute_query("UPDATE cars SET name=?, model=?, number_plate=?, rent_per_day=? WHERE id=?", (name, model, plate, r_val, self.car_data[0]), commit=True)
            else:
                database.execute_query("INSERT INTO cars (name, model, number_plate, rent_per_day) VALUES (?,?,?,?)", (name, model, plate, r_val), commit=True)
            self.accept()
        except: QMessageBox.error(self, "Conflict", "Ensure rent is numeric and plate is unique.")

class CarsTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self); style_manager.set_modern_layout(layout)
        header = QHBoxLayout(); title = QLabel("🚗 Company Fleet Management"); title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title); header.addStretch()
        self.add_btn = QPushButton("+ Register Vehicle"); self.add_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.add_btn.clicked.connect(self.add_c)
        header.addWidget(self.add_btn); layout.addLayout(header)
        
        sh = QFrame(); sh.setObjectName("card"); sh.setStyleSheet(style_manager.CARD_STYLE); s_lay = QHBoxLayout(sh); self.sq = QLineEdit(); self.sq.setPlaceholderText("Filter by name or plate..."); self.sq.textChanged.connect(self.load_data)
        s_lay.addWidget(QLabel("🔍")); s_lay.addWidget(self.sq, 1); layout.addWidget(sh)
        
        self.table = QTableWidget(); self.table.setStyleSheet(style_manager.TABLE_STYLE); self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Vehicle Name", "Model", "Plate #", "Daily Rent (Rs)", "Current Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        
        layout.addWidget(self.table)
        bt_lay = QHBoxLayout()
        self.ed = QPushButton("📝 Update Fleet Info"); self.ed.setStyleSheet(style_manager.BTN_SECONDARY); self.ed.clicked.connect(self.edit_c)
        self.dl = QPushButton("🗑️ Decommission Vehicle"); self.dl.setStyleSheet(style_manager.BTN_DANGER); self.dl.clicked.connect(self.del_c)
        bt_lay.addWidget(self.ed); bt_lay.addStretch(); bt_lay.addWidget(self.dl); layout.addLayout(bt_lay); self.load_data()

    def add_c(self):
        if CarDialog(self).exec_(): self.load_data()

    def edit_c(self):
        sel = self.table.selectedItems()
        if not sel: return
        cid = int(self.table.item(sel[0].row(), 0).text()); res = database.execute_query("SELECT * FROM cars WHERE id=?", (cid,))[0]
        if CarDialog(self, res).exec_(): self.load_data()

    def del_c(self):
        sel = self.table.selectedItems()
        if not sel: return
        cid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, "Security", "Confirm vehicle decommission?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            try: database.execute_query("DELETE FROM cars WHERE id=?", (cid,), commit=True); self.load_data()
            except: QMessageBox.critical(self, "Failure", "Vehicle is locked in history.")

    def load_data(self):
        q = f"%{self.sq.text().strip()}%"
        data = database.execute_query("SELECT id, name, model, number_plate, rent_per_day, status FROM cars WHERE name LIKE ? OR number_plate LIKE ?", (q, q))
        self.table.setRowCount(len(data))
        for r, row in enumerate(data):
            for i in range(6):
                val = row[i]; item = QTableWidgetItem(str(val))
                if i == 5:
                    if val == 'Available': item.setForeground(style_manager.QColor(style_manager.COLOR_SUCCESS)); item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                    elif val == 'Rented': item.setForeground(style_manager.QColor(style_manager.COLOR_PRIMARY)); item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                self.table.setItem(r, i, item)
