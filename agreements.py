import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QTextEdit, QFrame, QMessageBox,
                             QScrollArea, QSplitter)
from PyQt5.QtCore import Qt
import database
import style_manager

class AgreementsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)

        header = QHBoxLayout()
        title = QLabel("📄  Legal Agreement Templates")
        title.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header.addWidget(title)
        header.addStretch()
        self.print_btn = QPushButton("🖨️ Print Agreement")
        self.print_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.print_btn.clicked.connect(self.print_agreement)
        header.addWidget(self.print_btn)
        layout.addLayout(header)

        # Control Panel
        controls = QFrame()
        controls.setFixedHeight(80)
        controls.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(controls)
        c_lay = QHBoxLayout(controls)
        
        self.template_combo = QComboBox()
        self.template_combo.addItems(["Standard Rental Agreement", "Commercial Lease", "Short-Term Contract"])
        self.template_combo.setFixedHeight(40)
        
        self.rental_combo = QComboBox()
        self.rental_combo.setFixedHeight(40)
        self.rental_combo.addItem("Select Active Rental...", None)
        
        self.refresh_rentals()
        
        c_lay.addWidget(QLabel("Template:"))
        c_lay.addWidget(self.template_combo, 1)
        c_lay.addWidget(QLabel("Select Rental for Auto-Fill:"))
        c_lay.addWidget(self.rental_combo, 2)
        
        self.auto_fill_btn = QPushButton("Auto-Fill Data")
        self.auto_fill_btn.setStyleSheet(style_manager.BTN_SECONDARY)
        self.auto_fill_btn.clicked.connect(self.auto_fill)
        c_lay.addWidget(self.auto_fill_btn)
        
        layout.addWidget(controls)

        # Editor View
        self.editor = QTextEdit()
        self.editor.setStyleSheet(f"background: white; border-radius: 12px; border: 1px solid {style_manager.COLOR_BORDER}; font-family: 'Times New Roman'; font-size: 14pt; padding: 40px;")
        style_manager.apply_shadow(self.editor)
        layout.addWidget(self.editor)
        
        self.load_template(0)
        self.template_combo.currentIndexChanged.connect(self._on_template_change)

    def refresh_rentals(self):
        self.rental_combo.clear()
        self.rental_combo.addItem("Select Active Rental...", None)
        rentals = database.execute_query("""
            SELECT r.id, c.name, cr.name, r.start_date 
            FROM rentals r
            JOIN customers c ON r.customer_id = c.id
            JOIN cars cr ON r.car_id = cr.id
            WHERE r.actual_return_date IS NULL
            ORDER BY r.id DESC
        """)
        for r in rentals:
            self.rental_combo.addItem(f"#{r[0]} | {r[1]} | {r[2]} ({r[3]})", r[0])

    def _on_template_change(self, index):
        self.load_template(index)

    def load_template(self, index):
        tpls = [
            f"""<div align='center'><h1>VEHICLE RENTAL AGREEMENT</h1></div><br/>
            This Agreement is made on <b>[DATE]</b> between <b>{database.BUSINESS_NAME}</b> (Lessor) 
            and <b>[CUSTOMER_NAME]</b> (Lessee).<br/><br/>
            <b>1. VEHICLE DETAILS:</b><br/>
            Make/Model: [CAR_NAME]<br/>
            Number Plate: [CAR_PLATE]<br/><br/>
            <b>2. RENTAL PERIOD:</b><br/>
            Start Date: [START_DATE]<br/>
            Return Date: [END_DATE]<br/><br/>
            <b>3. PAYMENTS:</b><br/>
            Total Rent: Rs.[TOTAL_RENT]<br/>
            Advance Received: Rs.[ADVANCE]<br/>
            Remaining Balance: Rs.[REMAINING]<br/><br/>
            <b>4. TERMS & CONDITIONS:</b><br/>
            Lessee is responsible for all traffic fines and damages during the period.<br/><br/>
            ____________________<br/>Lessor Signature""",
            
            "<h1>COMMERCIAL LEASE AGREEMENT</h1><br/>Standard corporate template...",
            "<h1>SHORT-TERM CONTRACT</h1><br/>Daily rental terms..."
        ]
        self.editor.setHtml(tpls[index] if index < len(tpls) else "")

    def auto_fill(self):
        rid = self.rental_combo.itemData(self.rental_combo.currentIndex())
        if not rid: return
        
        data = database.execute_query("""
            SELECT c.name, cr.name, cr.number_plate, r.start_date, r.end_date, r.total_rent, r.advance_payment, r.remaining_amount
            FROM rentals r
            JOIN customers c ON r.customer_id = c.id
            JOIN cars cr ON r.car_id = cr.id
            WHERE r.id = ?
        """, (rid,))[0]
        
        html = self.editor.toHtml()
        html = html.replace("[DATE]", str(database.datetime.now().date()))
        html = html.replace("[CUSTOMER_NAME]", str(data[0]))
        html = html.replace("[CAR_NAME]", str(data[1]))
        html = html.replace("[CAR_PLATE]", str(data[2]))
        html = html.replace("[START_DATE]", str(data[3]))
        html = html.replace("[END_DATE]", str(data[4]))
        html = html.replace("[TOTAL_RENT]", str(data[5]))
        html = html.replace("[ADVANCE]", str(data[6]))
        html = html.replace("[REMAINING]", str(data[7]))
        self.editor.setHtml(html)

    def print_agreement(self):
        from PyQt5.QtPrintSupport import QPrintDialog, QPrinter
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec_() == QPrintDialog.Accepted:
            self.editor.print_(printer)
