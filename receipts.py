"""
receipts.py – Professional receipt dialog for Al Abbas Rent A Car
Prints two copies: Customer Copy & Office Copy.
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QTextBrowser, QHBoxLayout, QMessageBox
)
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtGui import QTextDocument
from datetime import datetime
import database

BUSINESS_NAME = "Al Abbas Rent A Car"
BUSINESS_TAGLINE = "Premium Car Rental Services"

def _build_receipt_html(data: dict, copy_lbl: str = "OFFICIAL RECEIPT") -> str:
    date_str = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    html = f"""
    <html><head><style>
        body {{ font-family: 'Segoe UI', sans-serif; width: 300px; margin: 0; padding: 10px; color: #333; }}
        .header {{ text-align: center; border-bottom: 2px solid #333; padding-bottom: 10px; }}
        .brand {{ font-size: 18px; font-weight: bold; }}
        .copy {{ font-size: 10px; color: #666; margin-top: 5px; }}
        .line {{ border-top: 1px dashed #999; margin: 10px 0; }}
        .row {{ display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 4px; }}
        .total {{ font-size: 14px; font-weight: bold; border-top: 1px solid #333; padding-top: 5px; margin-top: 10px; }}
        .footer {{ text-align: center; font-size: 10px; margin-top: 20px; color: #666; }}
    </style></head><body>
        <div class="header">
            <div class="brand">{BUSINESS_NAME.upper()}</div>
            <div>{BUSINESS_TAGLINE}</div>
            <div class="copy">{copy_lbl}</div>
        </div>
        <div class="line"></div>
        <div class="row"><span>Receipt ID:</span> <span>#RENT-{data['id']:04d}</span></div>
        <div class="row"><span>Date:</span> <span>{date_str}</span></div>
        
        <div class="line"></div>
        <div class="row"><b>CUSTOMER:</b> <span>{data['customer_name']}</span></div>
        <div class="row"><span>Phone:</span> <span>{data['phone']}</span></div>
        
        <div class="line"></div>
        <div class="row"><b>VEHICLE:</b> <span>{data['car_name']}</span></div>
        <div class="row"><span>Plate:</span> <span>{data['plate']}</span></div>
        
        <div class="line"></div>
        <div class="row"><span>Start Date:</span> <span>{data['start_date']}</span></div>
        <div class="row"><span>End Date:</span> <span>{data['end_date']}</span></div>
        <div class="row"><span>Duration:</span> <span>{data['total_days']} Days</span></div>
        
        <div class="line"></div>
        <div class="row"><span>Rent Total:</span> <span>Rs. {data['total_rent']:,.0f}</span></div>
        <div class="row"><span>Advance Paid:</span> <span>Rs. {data['advance']:,.0f}</span></div>
        <div class="row"><span>Damage/Fees:</span> <span>Rs. {data['damage']:,.0f}</span></div>
        <div class="row total"><span>REMAINING:</span> <span>Rs. {data['remaining']:,.0f}</span></div>
        
        <div class="footer">
            THANK YOU FOR CHOOSING AL ABBAS!<br>
            Drive Safely & Follow Traffic Rules.<br>
            <br>
            _______________________<br>
            Authorized Signature
        </div>
    </body></html>
    """
    return html

def generate_rental_receipt(rental_id):
    """Public helper to fetch data and show receipt for a rental ID."""
    res = database.execute_query("""
        SELECT r.id, c.name, c.phone, cr.name, cr.number_plate, r.start_date, r.end_date, 
               r.total_days, r.total_rent, r.advance_payment, r.remaining_amount, r.damage_charges
        FROM rentals r JOIN customers c ON r.customer_id = c.id JOIN cars cr ON r.car_id = cr.id
        WHERE r.id = ?
    """, (rental_id,))
    if not res: return
    r = res[0]
    data = {
        'id': r[0], 'customer_name': r[1], 'phone': r[2], 'car_name': r[3], 'plate': r[4],
        'start_date': r[5], 'end_date': r[6], 'total_days': r[7], 'total_rent': r[8],
        'advance': r[9], 'remaining': r[10], 'damage': r[11]
    }
    dlg = ReceiptDialog(None, data)
    dlg.exec_()

class ReceiptDialog(QDialog):
    def __init__(self, parent, data):
        super().__init__(parent)
        self.setWindowTitle("Print Official Receipt")
        self.data = data
        self.setMinimumWidth(380); self.setMinimumHeight(600)
        lay = QVBoxLayout(self)
        self.browser = QTextBrowser()
        self.browser.setHtml(_build_receipt_html(self.data))
        lay.addWidget(self.browser)
        
        btn_lay = QHBoxLayout()
        self.pr_btn = QPushButton("🖨️ Print 2 Copies (Customer + Office)")
        self.pr_btn.setStyleSheet("height: 40px; font-weight: bold; background: #333; color: white; border-radius: 5px;")
        self.pr_btn.clicked.connect(self.print_r)
        self.cl_btn = QPushButton("Close"); self.cl_btn.clicked.connect(self.accept)
        btn_lay.addWidget(self.pr_btn); btn_lay.addWidget(self.cl_btn)
        lay.addLayout(btn_lay)

    def print_r(self):
        printer = QPrinter()
        if QPrintDialog(printer, self).exec_() == QPrintDialog.Accepted:
            doc = QTextDocument()
            # Copy 1
            doc.setHtml(_build_receipt_html(self.data, "CUSTOMER COPY"))
            doc.print_(printer)
            # Copy 2
            doc.setHtml(_build_receipt_html(self.data, "OFFICE COPY"))
            doc.print_(printer)
            QMessageBox.information(self, "Printed", "Sent to printer.")
