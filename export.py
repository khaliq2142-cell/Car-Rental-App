from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QDateEdit, QFileDialog, QMessageBox, QFrame)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
import database
import csv
import style_manager

class ExportTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)

        # Page header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_lbl = QLabel("📤  Data Export & Archiving")
        title_lbl.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addWidget(header_widget)

        # Main Export Card
        export_card = QFrame()
        export_card.setObjectName("card")
        export_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(export_card)
        card_layout = QVBoxLayout(export_card)
        card_layout.setContentsMargins(30, 30, 30, 30)
        card_layout.setSpacing(25)
        
        info = QLabel("Select the data type and date range to generate a CSV export for spreadsheet analysis.")
        info.setStyleSheet(f"color: {style_manager.COLOR_TEXT_MUTED}; font-size: 15px;")
        info.setWordWrap(True)
        card_layout.addWidget(info)
        
        form_row = QHBoxLayout()
        form_row.setSpacing(20)
        
        self.export_type = QComboBox()
        self.export_type.addItems(["Rentals", "Expenses", "Customers"])
        self.export_type.setMinimumWidth(200)
        
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        
        form_row.addWidget(style_manager.create_form_row("Data Category", self.export_type))
        form_row.addWidget(style_manager.create_form_row("Start Date", self.start_date))
        form_row.addWidget(style_manager.create_form_row("End Date", self.end_date))
        card_layout.addLayout(form_row)
        
        # Action button
        self.export_btn = QPushButton("🚀  Browse Folder & Export CSV")
        self.export_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.export_btn.setFixedHeight(50)
        self.export_btn.clicked.connect(self.process_export)
        card_layout.addWidget(self.export_btn)
        
        layout.addWidget(export_card)
        layout.addStretch()
        
    def process_export(self):
        exp_type = self.export_type.currentText()
        s_date = self.start_date.date().toString(Qt.ISODate)
        e_date = self.end_date.date().toString(Qt.ISODate)
        
        save_path, _ = QFileDialog.getSaveFileName(self, f"Export {exp_type}", f"{exp_type.lower()}_export.csv", "CSV Files (*.csv)")
        
        if not save_path: return
        
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            headers = []
            rows = []
            
            if exp_type == "Rentals":
                cursor.execute("""
                    SELECT r.id, c.name, cr.number_plate, r.start_date, r.end_date, r.actual_return_date,
                           r.total_rent, r.advance_payment, r.remaining_amount, r.payment_status, r.final_amount
                    FROM rentals r
                    JOIN customers c ON r.customer_id = c.id
                    JOIN cars cr ON r.car_id = cr.id
                    WHERE r.start_date >= ? AND r.start_date <= ?
                """, (s_date, e_date))
                headers = ["Rent ID", "Customer", "Car Plate", "Start Date", "Expected End", "Actual Return", 
                           "Total Rent", "Advance", "Remaining", "Payment Status", "Final Settled Amount"]
                rows = cursor.fetchall()
                
            elif exp_type == "Expenses":
                cursor.execute("""
                    SELECT e.id, e.date, e.title, e.amount, c.number_plate, e.description
                    FROM expenses e
                    LEFT JOIN cars c ON e.car_id = c.id
                    WHERE e.date >= ? AND e.date <= ?
                """, (s_date, e_date))
                headers = ["ID", "Date", "Title", "Amount", "Related Car", "Description"]
                rows = cursor.fetchall()
                
            elif exp_type == "Customers":
                cursor.execute("SELECT id, name, cnic, phone, address, license_number FROM customers")
                headers = ["ID", "Name", "CNIC", "Phone", "Address", "License"]
                rows = cursor.fetchall()
                
            with open(save_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
                
            QMessageBox.information(self, "Success", f"Data exported successfully to:\n{save_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export data: {e}")
        finally:
            conn.close()
