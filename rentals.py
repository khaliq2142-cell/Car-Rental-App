import sqlite3
import os
import shutil
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QFormLayout, QMessageBox, QDialog, QComboBox, QDateEdit, 
                             QFileDialog, QFrame, QHeaderView, QGridLayout, QAbstractItemView)
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QFont, QColor
import database
import receipts
import auth
import style_manager

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
if not os.path.exists(UPLOAD_DIR): os.makedirs(UPLOAD_DIR)

class RentalDialog(QDialog):
    def __init__(self, parent=None, customer_id=None):
        super().__init__(parent)
        self.setWindowTitle("📜 New Rental Booking (Financial Authorization Required)")
        self.setMinimumWidth(700); self.setModal(True); self.photos_before = []
        
        main_layout = QVBoxLayout(self); style_manager.set_modern_layout(main_layout)
        head = QLabel("NEW RENTAL REGISTRATION"); head.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};"); main_layout.addWidget(head)
        
        card = QFrame(); card.setObjectName("card"); card.setStyleSheet(style_manager.CARD_STYLE); style_manager.apply_shadow(card)
        grid = QGridLayout(card); grid.setContentsMargins(30, 30, 30, 30); grid.setSpacing(20)
        
        self.customer_combo = QComboBox(); self.customers = database.execute_query("SELECT id, name, cnic, rating FROM customers")
        for cid, name, cnic, rating in self.customers: 
            self.customer_combo.addItem(f"{name} ({cnic}) - {rating}", cid)
        
        if customer_id:
            idx = self.customer_combo.findData(customer_id)
            if idx >= 0: self.customer_combo.setCurrentIndex(idx)
            
        self.car_combo = QComboBox(); self.cars = database.get_available_cars()
        for car in self.cars: self.car_combo.addItem(f"{car[1]} - {car[3]} (Rs.{car[4]}/day)", car[0])
            
        self.start_date = QDateEdit(QDate.currentDate()); self.start_date.setCalendarPopup(True)
        self.end_date = QDateEdit(QDate.currentDate().addDays(1)); self.end_date.setCalendarPopup(True)
        self.cond_in = QLineEdit(); self.adv_in  = QLineEdit("0.0")
        
        # ── REAL-TIME FORMATTING ──────────────────────────────────────────────
        self.cond_in.textChanged.connect(lambda: self._fmt_live(self.cond_in, style_manager.format_name))

        grid.addWidget(QLabel("<b>SELECT CUSTOMER:</b>"), 0, 0); grid.addWidget(self.customer_combo, 0, 1)
        grid.addWidget(QLabel("<b>SELECT CAR:</b>"), 1, 0); grid.addWidget(self.car_combo, 1, 1)
        grid.addWidget(QLabel("<b>RENTAL PERIOD:</b>"), 2, 0); date_lay = QHBoxLayout(); date_lay.setSpacing(10); date_lay.addWidget(self.start_date); date_lay.addWidget(QLabel("TO")); date_lay.addWidget(self.end_date)
        grid.addLayout(date_lay, 2, 1)
        grid.addWidget(QLabel("<b>BEFORE CONDITION:</b>"), 3, 0); grid.addWidget(self.cond_in, 3, 1)
        
        photo_btn = QPushButton("📷 Pick Car Photos (Evidence)"); photo_btn.setStyleSheet(style_manager.BTN_SECONDARY); photo_btn.clicked.connect(self.pick_ph)
        grid.addWidget(photo_btn, 4, 0, 1, 2); self.ph_lbl = QLabel("0 photos picked"); self.ph_lbl.setStyleSheet("color: #6B7280; font-size: 13px; font-style: italic;"); grid.addWidget(self.ph_lbl, 5, 0, 1, 2)
        grid.addWidget(QLabel("<b>ADVANCE PAYMENT (RS.):</b>"), 6, 0); grid.addWidget(self.adv_in, 6, 1)
        
        main_layout.addWidget(card)
        btn_lay = QHBoxLayout(); btn_lay.addStretch()
        self.cancel_btn = QPushButton("Cancel"); self.cancel_btn.setStyleSheet(style_manager.BTN_SECONDARY); self.cancel_btn.clicked.connect(self.reject)
        self.save_btn = QPushButton("🚀 Confirm & Print Receipt"); self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.save_btn.clicked.connect(self.save)
        btn_lay.addWidget(self.cancel_btn); btn_lay.addWidget(self.save_btn); main_layout.addLayout(btn_lay)
        self.customer_combo.currentIndexChanged.connect(self.check_r)

    def _fmt_live(self, widget, func):
        cur = widget.cursorPosition(); orig = widget.text(); fmt = func(orig)
        if fmt != orig: widget.setText(fmt); widget.setCursorPosition(cur)

    def check_r(self):
        cid = self.customer_combo.itemData(self.customer_combo.currentIndex()); c = next((x for x in self.customers if x[0] == cid), None)
        if c and c[3] in ['Risky', 'Blacklisted']:
            QMessageBox.critical(self, "Risk Assessment", f"STOP: This customer is {c[3].upper()}! Take heavy advance.")

    def pick_ph(self):
        f, _ = QFileDialog.getOpenFileNames(self, "Select Evidence", "", "Images (*.png *.jpg *.jpeg)")
        if f: self.photos_before = f; self.ph_lbl.setText(f"✅ {len(f)} photos selected for archival.")

    def save(self):
        cid = self.customer_combo.itemData(self.customer_combo.currentIndex()); carid = self.car_combo.itemData(self.car_combo.currentIndex())
        if not cid or not carid: return
        st = self.start_date.date().toString(Qt.ISODate); en = self.end_date.date().toString(Qt.ISODate)
        try:
            adv = float(self.adv_in.text() or 0); c_data = next(x for x in self.cars if x[0] == carid)
            days = self.start_date.date().daysTo(self.end_date.date())
            if days <= 0: days = 1
            tot = days * c_data[4]; rem = tot - adv; cond = style_manager.format_name(self.cond_in.text())
            
            rid = database.execute_query("INSERT INTO rentals (customer_id, car_id, start_date, end_date, total_days, total_rent, advance_payment, remaining_amount, condition_before) VALUES (?,?,?,?,?,?,?,?,?)", (cid, carid, st, en, days, tot, adv, rem, cond), commit=True)
            for f in self.photos_before:
                fn = f"before_{rid}_{os.path.basename(f)}"; shutil.copy(f, os.path.join(UPLOAD_DIR, fn))
                database.execute_query("INSERT INTO rental_documents (rental_id, type, file_path, date) VALUES (?,?,?,?)", (rid, 'Before', fn, st), commit=True)
            
            database.execute_query("INSERT INTO payment_history (rental_id, date, amount, remaining) VALUES (?,?,?,?)", (rid, st, adv, rem), commit=True)
            database.execute_query("UPDATE cars SET status='Rented' WHERE id=?", (carid,), commit=True)
            QMessageBox.information(self, "Success", f"Rental # {rid} realized successfully.")
            receipts.generate_rental_receipt(rid); self.accept()
        except Exception as e: QMessageBox.critical(self, "Error", str(e))

class CloseRentalDialog(QDialog):
    def __init__(self, parent, rental_id, car_id, balance):
        super().__init__(parent); self.setWindowTitle("🚗 Final Inspection & Return Completion"); self.rid, self.car_id, self.bal = rental_id, car_id, balance; self.ph_after = []
        lay = QVBoxLayout(self); style_manager.set_modern_layout(lay)
        card = QFrame(); card.setObjectName("card"); card.setStyleSheet(style_manager.CARD_STYLE); g = QGridLayout(card); g.setContentsMargins(25, 25, 25, 25); g.setSpacing(15)
        self.rd = QDateEdit(QDate.currentDate()); self.rd.setCalendarPopup(True); self.dmg = QLineEdit("0.0"); self.cond = QLineEdit()
        self.cond.textChanged.connect(lambda: self._fmt_live(self.cond, style_manager.format_name))
        g.addWidget(QLabel("<b>RETURN DATE:</b>"), 0, 0); g.addWidget(self.rd, 0, 1)
        g.addWidget(QLabel("<b>FINAL CONDITION:</b>"), 1, 0); g.addWidget(self.cond, 1, 1)
        g.addWidget(QLabel("<b>DAMAGE CHARGES:</b>"), 2, 0); g.addWidget(self.dmg, 2, 1); btn_ph = QPushButton("📷 Pick Return Evidence"); btn_ph.clicked.connect(self.pick)
        g.addWidget(btn_ph, 3, 0, 1, 2); btn = QPushButton("🏁 COMPLETE RETURN"); btn.setStyleSheet(style_manager.BTN_PRIMARY); btn.clicked.connect(self.save)
        g.addWidget(btn, 4, 1); lay.addWidget(card)

    def _fmt_live(self, widget, func):
        cur = widget.cursorPosition(); orig = widget.text(); fmt = func(orig)
        if fmt != orig: widget.setText(fmt); widget.setCursorPosition(cur)

    def pick(self):
        f, _ = QFileDialog.getOpenFileNames(self, "Select Photos", "", "Images (*.png *.jpg *.jpeg)")
        if f: self.ph_after = f

    def save(self):
        try:
            d = float(self.dmg.text() or 0); rd_str = self.rd.date().toString(Qt.ISODate); cond = style_manager.format_name(self.cond.text())
            database.execute_query("UPDATE rentals SET actual_return_date=?, damage_charges=?, remaining_amount=?, condition_after=? WHERE id=?", (rd_str, d, self.bal+d, cond, self.rid), commit=True)
            for f in self.ph_after:
                fn = f"after_{self.rid}_{os.path.basename(f)}"; shutil.copy(f, os.path.join(UPLOAD_DIR, fn))
                database.execute_query("INSERT INTO rental_documents (rental_id, type, file_path, date) VALUES (?,?,?,?)", (self.rid, 'After', fn, rd_str), commit=True)
            database.execute_query("UPDATE cars SET status='Available' WHERE id=?", (self.car_id,), commit=True); self.accept()
        except: QMessageBox.error(self, "Validation", "Cost must be numeric.")

class RentalsTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self); style_manager.set_modern_layout(layout)
        header = QHBoxLayout(); title = QLabel("📋 Rental Management Center"); title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title); header.addStretch()
        self.add_btn = QPushButton("+ New Booking"); self.add_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.add_btn.clicked.connect(self.add_r)
        header.addWidget(self.add_btn); layout.addLayout(header)
        
        sh = QFrame(); sh.setObjectName("card"); sh.setStyleSheet(style_manager.CARD_STYLE); s_lay = QHBoxLayout(sh); self.sq = QLineEdit(); self.sq.setPlaceholderText("Filter current bookings..."); self.sq.textChanged.connect(self.load_data)
        s_lay.addWidget(QLabel("🔍")); s_lay.addWidget(self.sq, 1); layout.addWidget(sh)
        
        self.table = QTableWidget(); self.table.setStyleSheet(style_manager.TABLE_STYLE); self.table.setColumnCount(12)
        self.table.setHorizontalHeaderLabels(["ID", "Customer", "Car", "Plate", "Start", "End", "Days", "Rent", "Paid", "Balance", "Payment", "Return Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        
        layout.addWidget(self.table)
        control_lay = QHBoxLayout()
        self.pay_btn = QPushButton("💰 Add Payment"); self.pay_btn.setStyleSheet(style_manager.BTN_SECONDARY); self.pay_btn.clicked.connect(self.pay)
        self.ret_btn = QPushButton("🚗 Return Vehicle"); self.ret_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.ret_btn.clicked.connect(self.close_r)
        self.del_btn = QPushButton("🗑️ Kill Record"); self.del_btn.setStyleSheet(style_manager.BTN_DANGER); self.del_btn.clicked.connect(self.del_r)
        if auth.get_current_role() != 'Admin': self.del_btn.setEnabled(False)
        control_lay.addWidget(self.pay_btn); control_lay.addWidget(self.ret_btn); control_lay.addStretch(); control_lay.addWidget(self.del_btn)
        layout.addLayout(control_lay); self.load_data()

    def add_r(self, customer_id=None):
        if RentalDialog(self, customer_id=customer_id).exec_(): self.load_data()

    def pay(self):
        sel = self.table.selectedItems()
        if not sel: return
        rid = int(self.table.item(sel[0].row(), 0).text()); bal = float(self.table.item(sel[0].row(), 9).text())
        if bal <= 0: QMessageBox.information(self, "Paid", "Balance is zero."); return
        amt, ok = __import__('PyQt5.QtWidgets', fromlist=['QInputDialog']).QInputDialog.getDouble(self, "Add Payment", "Amount Rs:", 0, 0, bal)
        if ok and amt > 0:
            database.execute_query("INSERT INTO payment_history (rental_id, date, amount, remaining) VALUES (?,?,?,?)", (rid, datetime.now().date().isoformat(), amt, bal-amt), commit=True)
            database.execute_query("UPDATE rentals SET advance_payment = advance_payment + ?, remaining_amount = ? WHERE id = ?", (amt, bal-amt, rid), commit=True); self.load_data()

    def close_r(self):
        sel = self.table.selectedItems()
        if not sel: return
        rid = int(self.table.item(sel[0].row(), 0).text()); res = database.execute_query("SELECT car_id, remaining_amount, actual_return_date FROM rentals WHERE id=?", (rid,))[0]
        if res[2]: QMessageBox.information(self, "Completed", "This rental is already closed."); return
        if CloseRentalDialog(self, rid, res[0], res[1]).exec_(): self.load_data()

    def del_r(self):
        sel = self.table.selectedItems()
        if not sel: return
        rid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, "Security", "Confirm deletion of rental log? (Admin Only)", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            database.execute_query("DELETE FROM payment_history WHERE rental_id=?", (rid,), commit=True)
            database.execute_query("DELETE FROM rental_documents WHERE rental_id=?", (rid,), commit=True)
            database.execute_query("DELETE FROM rentals WHERE id=?", (rid,), commit=True); self.load_data()

    def load_data(self):
        q = f"%{self.sq.text().strip()}%"
        data = database.execute_query("""
            SELECT r.id, c.name, cr.name, cr.number_plate, r.start_date, r.end_date, r.total_days,
                   r.total_rent, r.advance_payment, r.remaining_amount, r.payment_status, r.actual_return_date
            FROM rentals r JOIN customers c ON r.customer_id = c.id JOIN cars cr ON r.car_id = cr.id
            WHERE c.name LIKE ? OR cr.number_plate LIKE ? OR r.id LIKE ? ORDER BY r.id DESC
        """, (q, q, q))
        self.table.setRowCount(len(data))
        for r, row in enumerate(data):
            for c, val in enumerate(row):
                item = QTableWidgetItem(str(val) if val is not None else "---")
                if c == 9 and float(row[9]) > 0: item.setForeground(Qt.red); item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                elif c == 11 and val: item.setForeground(Qt.green); item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                self.table.setItem(r, c, item)
