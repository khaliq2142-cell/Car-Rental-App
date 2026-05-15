from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QMessageBox, QDialog, QHeaderView, QFrame, QComboBox, QDateEdit, QAbstractItemView)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor
import database
import auth
import style_manager

class MaintenanceDialog(QDialog):
    def __init__(self, parent=None, maint_data=None):
        super().__init__(parent)
        self.setWindowTitle("Modify Maintenance Log" if maint_data else "Schedule New Vehicle Service")
        self.maint_data = maint_data
        self.setMinimumWidth(500); self.setModal(True)
        
        main_layout = QVBoxLayout(self); style_manager.set_modern_layout(main_layout)
        # Header
        head = QLabel("VEHICLE HEALTH SERVICE CENTER")
        head.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};")
        main_layout.addWidget(head)

        card = QFrame(); card.setObjectName("card"); card.setStyleSheet(style_manager.CARD_STYLE); style_manager.apply_shadow(card)
        form_layout = QVBoxLayout(card); form_layout.setContentsMargins(30,30,30,30); form_layout.setSpacing(15)
        
        self.car_in = QComboBox(); self.cars = database.get_all_cars()
        for c in self.cars: self.car_in.addItem(f"{c[1]} ({c[3]})", c[0])
        self.type_in = QComboBox(); self.type_in.addItems(["Oil Change", "Brake Pad", "Tuning", "Tyre Change", "Battery", "Body Work", "Other"])
        self.date_in = QDateEdit(QDate.currentDate()); self.date_in.setCalendarPopup(True)
        self.due_in = QDateEdit(QDate.currentDate().addDays(30)); self.due_in.setCalendarPopup(True)
        self.cost_in = QLineEdit("0.0"); self.notes_in = QLineEdit()

        for lbl, w in [("SELECT VEHICLE *", self.car_in), ("SERVICE TYPE *", self.type_in), 
                       ("SERVICE DATE *", self.date_in), ("NEXT DUE DATE *", self.due_in), 
                       ("SERVICE COST (RS.) *", self.cost_in), ("SERVICE NOTES", self.notes_in)]:
            form_layout.addWidget(style_manager.create_form_row(lbl, w))
        
        if self.maint_data:
            cid = self.maint_data[1]
            for i in range(self.car_in.count()):
                if self.car_in.itemData(i) == cid: self.car_in.setCurrentIndex(i); break
            self.type_in.setCurrentText(self.maint_data[2]); self.date_in.setDate(QDate.fromString(self.maint_data[3], Qt.ISODate))
            self.due_in.setDate(QDate.fromString(self.maint_data[4], Qt.ISODate)); self.cost_in.setText(str(self.maint_data[5]))
            self.notes_in.setText(self.maint_data[6] or "")

        btn_lay = QHBoxLayout(); btn_lay.addStretch()
        self.save_btn = QPushButton("🛠️ Finalize Service Check"); self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.save_btn.clicked.connect(self.save)
        btn_lay.addWidget(self.save_btn); form_layout.addLayout(btn_lay); main_layout.addWidget(card)

    def save(self):
        try:
            cid = self.car_in.itemData(self.car_in.currentIndex()); cost = float(self.cost_in.text() or 0)
            d = self.date_in.date().toString(Qt.ISODate); du = self.due_in.date().toString(Qt.ISODate)
            if self.maint_data:
                database.execute_query("UPDATE maintenance SET car_id=?, service_type=?, last_service_date=?, next_due=?, cost=?, notes=? WHERE id=?", (cid, self.type_in.currentText(), d, du, cost, self.notes_in.text(), self.maint_data[0]), commit=True)
            else:
                database.execute_query("INSERT INTO maintenance (car_id, service_type, last_service_date, next_due, cost, notes) VALUES (?,?,?,?,?,?)", (cid, self.type_in.currentText(), d, du, cost, self.notes_in.text()), commit=True)
            self.accept()
        except: QMessageBox.error(self, "Validation", "Cost must be numeric.")

class MaintenanceTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self); style_manager.set_modern_layout(layout)
        header = QHBoxLayout(); title = QLabel("🛠️ Fleet Maintenance Control"); title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title); header.addStretch()
        self.add_btn = QPushButton("+ Register Service"); self.add_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.add_btn.clicked.connect(self.add_m)
        header.addWidget(self.add_btn); layout.addLayout(header)
        
        sh = QFrame(); sh.setObjectName("card"); sh.setStyleSheet(style_manager.CARD_STYLE); s_lay = QHBoxLayout(sh); self.sq = QLineEdit(); self.sq.setPlaceholderText("Search by vehicle or service type..."); self.sq.textChanged.connect(self.load_data)
        s_lay.addWidget(QLabel("🔍")); s_lay.addWidget(self.sq, 1); layout.addWidget(sh)
        
        self.table = QTableWidget(); self.table.setStyleSheet(style_manager.TABLE_STYLE); self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Vehicle Asset", "Service Type", "Last Check", "Next Scheduled", "Cost (Rs)", "Notes"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.verticalHeader().setVisible(False)
        
        # 🔒 SECURITY: Disable In-Place Cell Editing
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        
        layout.addWidget(self.table)
        bt_lay = QHBoxLayout()
        self.ed = QPushButton("📝 Review Logs"); self.ed.setStyleSheet(style_manager.BTN_SECONDARY); self.ed.clicked.connect(self.edit_m)
        self.dl = QPushButton("🗑️ Remove Entry"); self.dl.setStyleSheet(style_manager.BTN_DANGER); self.dl.clicked.connect(self.del_m)
        bt_lay.addWidget(self.ed); bt_lay.addStretch(); bt_lay.addWidget(self.dl); layout.addLayout(bt_lay); self.load_data()

    def add_m(self):
        if MaintenanceDialog(self).exec_(): self.load_data()

    def edit_m(self):
        sel = self.table.selectedItems()
        if not sel: return
        mid = int(self.table.item(sel[0].row(), 0).text()); res = database.execute_query("SELECT * FROM maintenance WHERE id=?", (mid,))[0]
        if MaintenanceDialog(self, res).exec_(): self.load_data()

    def del_m(self):
        sel = self.table.selectedItems()
        if not sel: return
        mid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, "Security", "Delete this maintenance event forever?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            database.execute_query("DELETE FROM maintenance WHERE id=?", (mid,), commit=True); self.load_data()

    def load_data(self):
        q = f"%{self.sq.text().strip()}%"
        data = database.execute_query("""
            SELECT m.id, c.name || ' (' || c.number_plate || ')', m.service_type, m.last_service_date, m.next_due, m.cost, m.notes 
            FROM maintenance m JOIN cars c ON m.car_id = c.id
            WHERE c.name LIKE ? OR m.service_type LIKE ? OR c.number_plate LIKE ?
        """, (q, q, q))
        self.table.setRowCount(len(data))
        for r, row in enumerate(data):
            for i in range(7):
                item = QTableWidgetItem(str(row[i]) if row[i] is not None else "---")
                if i == 5: item.setForeground(style_manager.QColor(style_manager.COLOR_DANGER)); item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                self.table.setItem(r, i, item)
