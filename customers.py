import os
import shutil
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QMessageBox, QDialog, QFileDialog, QHeaderView, QFrame, 
                             QComboBox, QAbstractItemView, QListWidget, QListWidgetItem,
                             QTabWidget, QScrollArea, QSplitter)
from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QIcon, QPixmap
import database
import auth
import style_manager

class CustomerDialog(QDialog):
    def __init__(self, parent=None, customer_data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Record" if customer_data else "Registration Center - New Customer")
        self.customer_data = customer_data
        self.setMinimumWidth(650)
        self.setModal(True)
        self.cnic_image_path = None
        
        main_layout = QVBoxLayout(self)
        style_manager.set_modern_layout(main_layout)
        
        # Header
        head = QLabel("CUSTOMER IDENTIFICATION FORM")
        head.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};")
        main_layout.addWidget(head)

        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(card)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        content_widget = QWidget()
        form_layout = QVBoxLayout(content_widget)
        form_layout.setContentsMargins(30,30,30,30)
        form_layout.setSpacing(15)
        
        # Fields
        self.name_in = QLineEdit(); self.name_in.setPlaceholderText("e.g. Abdul Khaliq")
        self.cnic_in = QLineEdit(); self.cnic_in.setPlaceholderText("XXXXX-XXXXXXX-X")
        self.phone_in = QLineEdit(); self.phone_in.setPlaceholderText("03XX-XXXXXXX")
        self.address_in = QLineEdit(); self.address_in.setPlaceholderText("Full Address")
        self.city_in = QLineEdit(); self.city_in.setPlaceholderText("City Name")
        self.license_in = QLineEdit(); self.license_in.setPlaceholderText("License Number")
        self.ref_in = QLineEdit(); self.ref_in.setPlaceholderText("Reference Name/Phone (Optional)")
        
        self.status_in = QComboBox(); self.status_in.addItems(["Good", "Normal", "Risky", "Blacklisted"]); self.status_in.setCurrentText("Normal")
        self.tag_in = QComboBox(); self.tag_in.addItems(["New", "Regular", "VIP"]); self.tag_in.setCurrentText("New")
        
        self.notes_in = QLineEdit(); self.notes_in.setPlaceholderText("Behavior notes, internal remarks...")

        # ── REAL-TIME FORMATTING ──────────────────────────────────────────────
        self.name_in.textChanged.connect(lambda: self._fmt_live(self.name_in, style_manager.format_name))
        self.cnic_in.textChanged.connect(lambda: self._fmt_live(self.cnic_in, style_manager.format_cnic))
        self.phone_in.textChanged.connect(lambda: self._fmt_live(self.phone_in, style_manager.format_phone))
        self.license_in.textChanged.connect(lambda: self._fmt_live(self.license_in, style_manager.format_plate))

        fields = [
            ("FULL NAME (AS PER CNIC) *", self.name_in),
            ("CNIC NUMBER (UNIQUE) *", self.cnic_in),
            ("PHONE NUMBER (PRIMARY) *", self.phone_in),
            ("RESIDENTIAL ADDRESS", self.address_in),
            ("CITY", self.city_in),
            ("DRIVING LICENSE ID", self.license_in),
            ("REFERENCE", self.ref_in),
            ("RISK STATUS", self.status_in),
            ("CUSTOMER TAG", self.tag_in),
            ("REMARKS / NOTES", self.notes_in)
        ]
        
        for lbl, w in fields:
            form_layout.addWidget(style_manager.create_form_row(lbl, w))
        
        self.img_btn = QPushButton("📷 Upload CNIC / Identification"); self.img_btn.setStyleSheet(style_manager.BTN_SECONDARY); self.img_btn.clicked.connect(self.upload)
        form_layout.addWidget(self.img_btn)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        
        if self.customer_data:
            # id, name, cnic, phone, address, license, cnic_image, rating, city, reference, tags, notes
            self.name_in.setText(self.customer_data[1])
            self.cnic_in.setText(self.customer_data[2])
            self.phone_in.setText(self.customer_data[3])
            self.address_in.setText(self.customer_data[4] or "")
            self.license_in.setText(self.customer_data[5] or "")
            self.cnic_image_path = self.customer_data[6]
            self.status_in.setCurrentText(self.customer_data[7] or "Normal")
            # Database might have None if newly migrated
            if len(self.customer_data) > 8:
                self.city_in.setText(self.customer_data[8] or "")
                self.ref_in.setText(self.customer_data[9] or "")
                self.tag_in.setCurrentText(self.customer_data[10] or "New")
                self.notes_in.setText(self.customer_data[11] or "")

        btn_lay = QHBoxLayout(); btn_lay.addStretch()
        cancel_btn = QPushButton("Cancel"); cancel_btn.setStyleSheet(style_manager.BTN_SECONDARY); cancel_btn.clicked.connect(self.reject)
        self.save_btn = QPushButton("🚀 Save Record"); self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.save_btn.clicked.connect(self.save)
        btn_lay.addWidget(cancel_btn); btn_lay.addWidget(self.save_btn)
        main_layout.addLayout(btn_lay)

    def _fmt_live(self, widget, func):
        cur = widget.cursorPosition()
        orig = widget.text()
        fmt = func(orig)
        if fmt != orig:
            widget.setText(fmt)
            if len(fmt) > len(orig): widget.setCursorPosition(cur + 1)
            else: widget.setCursorPosition(cur)

    def upload(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg *.pdf)")
        if file:
            dest = os.path.join(os.path.dirname(__file__), "uploads", "customers")
            if not os.path.exists(dest): os.makedirs(dest)
            ext = os.path.splitext(file)[1]
            path = os.path.join(dest, f"doc_{self.cnic_in.text().replace('-','')}_{int(datetime.now().timestamp())}{ext}")
            shutil.copy(file, path)
            self.cnic_image_path = path
            QMessageBox.information(self, "Success", "Document linked successfully.")

    def save(self):
        name = style_manager.format_name(self.name_in.text())
        cnic = style_manager.format_cnic(self.cnic_in.text())
        phone = style_manager.format_phone(self.phone_in.text())
        lic = style_manager.format_plate(self.license_in.text())
        
        if not name or not cnic or not phone:
            QMessageBox.warning(self, "Error", "Mandatory (*) fields must be completed."); return
            
        c_raw = "".join(filter(str.isdigit, cnic))
        if len(c_raw) != 13:
            QMessageBox.warning(self, "Invalid CNIC", "CNIC must be exactly 13 digits."); return
            
        p_raw = "".join(filter(str.isdigit, phone))
        if len(p_raw) != 11:
            QMessageBox.warning(self, "Invalid Phone", "Phone must be 11 digits."); return
            
        try:
            if self.customer_data:
                database.execute_query("""
                    UPDATE customers SET 
                    name=?, cnic=?, phone=?, address=?, license_number=?, 
                    cnic_image_path=?, rating=?, city=?, reference=?, tags=?, notes=? 
                    WHERE id=?""", 
                    (name, cnic, phone, self.address_in.text(), lic, 
                     self.cnic_image_path, self.status_in.currentText(), self.city_in.text(), 
                     self.ref_in.text(), self.tag_in.currentText(), self.notes_in.text(), 
                     self.customer_data[0]), commit=True)
            else:
                database.execute_query("""
                    INSERT INTO customers (name, cnic, phone, address, license_number, cnic_image_path, rating, city, reference, tags, notes) 
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)""", 
                    (name, cnic, phone, self.address_in.text(), lic, 
                     self.cnic_image_path, self.status_in.currentText(), self.city_in.text(), 
                     self.ref_in.text(), self.tag_in.currentText(), self.notes_in.text()), commit=True)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Conflict", f"Data validation failed: CNIC or Phone may already exist.\n{str(e)}")

class SummaryCard(QFrame):
    def __init__(self, title, val, color="#4F46E5"):
        super().__init__()
        self.setObjectName("card")
        self.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid #E5E7EB;
                padding: 15px;
            }}
        """)
        style_manager.apply_shadow(self)
        lay = QVBoxLayout(self)
        tit = QLabel(title); tit.setStyleSheet("color: #6B7280; font-size: 13px; font-weight: 600;")
        self.val_lbl = QLabel(val); self.val_lbl.setStyleSheet(f"color: {color}; font-size: 22px; font-weight: 800;")
        lay.addWidget(tit); lay.addWidget(self.val_lbl)

    def update_val(self, val): self.val_lbl.setText(val)

class CustomerProfile(QWidget):
    repeat_requested = pyqtSignal(int) # emits customer_id

    def __init__(self):
        super().__init__()
        self.customer_id = None
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 0, 20, 20)
        self.layout.setSpacing(20)

        # Profile is empty by default
        self.placeholder = QLabel("Select a customer from the left to view details")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet("color: #9CA3AF; font-size: 18px;")
        self.layout.addWidget(self.placeholder)

        self.content = QWidget()
        self.content_lay = QVBoxLayout(self.content)
        self.content_lay.setContentsMargins(0, 0, 0, 0)
        self.content_lay.setSpacing(25)
        
        # --- Top Section: Info & Summary ---
        top_hbox = QHBoxLayout()
        
        # Left: Customer Basic Info
        self.info_card = QFrame()
        self.info_card.setObjectName("card")
        self.info_card.setStyleSheet(style_manager.CARD_STYLE)
        info_lay = QVBoxLayout(self.info_card)
        info_lay.setContentsMargins(25, 25, 25, 25)
        
        self.name_lbl = QLabel("Customer Name"); self.name_lbl.setStyleSheet("font-size: 24px; font-weight: 800; color: #111827;")
        self.tag_lbl = QLabel("NEW"); self.tag_lbl.setStyleSheet("padding: 4px 12px; border-radius: 12px; background: #E0F2FE; color: #0284C7; font-weight: bold; font-size: 11px;")
        tag_lay = QHBoxLayout(); tag_lay.addWidget(self.name_lbl); tag_lay.addWidget(self.tag_lbl); tag_lay.addStretch()
        
        info_lay.addLayout(tag_lay)
        info_lay.addSpacing(10)
        
        self.cnic_lbl = self._create_info_row("🆔 CNIC:", "---")
        self.phone_lbl = self._create_info_row("📞 Phone:", "---")
        self.city_lbl = self._create_info_row("📍 City:", "---")
        self.license_lbl = self._create_info_row("🚗 License:", "---")
        self.ref_lbl = self._create_info_row("🤝 Reference:", "---")
        
        info_lay.addWidget(self.cnic_lbl); info_lay.addWidget(self.phone_lbl)
        info_lay.addWidget(self.city_lbl); info_lay.addWidget(self.license_lbl)
        info_lay.addWidget(self.ref_lbl)
        
        top_hbox.addWidget(self.info_card, 2)
        
        # Right: Summary Cards
        summary_grid = QVBoxLayout()
        summary_grid.setSpacing(15)
        self.card_rentals = SummaryCard("Total Rentals", "0")
        self.card_paid = SummaryCard("Total Paid", "Rs. 0", style_manager.COLOR_SUCCESS)
        self.card_balance = SummaryCard("Pending Balance", "Rs. 0", style_manager.COLOR_DANGER)
        self.card_last = SummaryCard("Last Rental", "N/A", style_manager.COLOR_PURPLE)
        
        summary_grid.addWidget(self.card_rentals); summary_grid.addWidget(self.card_paid)
        summary_grid.addWidget(self.card_balance); summary_grid.addWidget(self.card_last)
        
        top_hbox.addLayout(summary_grid, 1)
        self.content_lay.addLayout(top_hbox)

        # --- Alert Area (Section 10) ---
        self.alert_frame = QFrame()
        self.alert_frame.setStyleSheet("background: #FEF2F2; border: 1px solid #FCA5A5; border-radius: 10px; padding: 10px;")
        self.alert_lbl = QLabel("⚠️ WARNING: This customer has a pending balance of Rs. 0!")
        self.alert_lbl.setStyleSheet("color: #B91C1C; font-weight: bold;")
        QHBoxLayout(self.alert_frame).addWidget(self.alert_lbl)
        self.content_lay.addWidget(self.alert_frame)
        self.alert_frame.hide()

        # --- Tabs Section ---
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #E5E7EB; border-radius: 12px; background: white; top: -1px; }
            QTabBar::tab { background: #F3F4F6; padding: 12px 25px; margin-right: 5px; border-top-left-radius: 12px; border-top-right-radius: 12px; color: #6B7280; font-weight: 600; }
            QTabBar::tab:selected { background: white; color: #4F46E5; border: 1px solid #E5E7EB; border-bottom: none; }
        """)
        
        # 1. Rental History
        self.tab_history = QWidget()
        hist_lay = QVBoxLayout(self.tab_history)
        self.table_hist = QTableWidget()
        self.table_hist.setColumnCount(6)
        self.table_hist.setHorizontalHeaderLabels(["Date", "Vehicle", "Days", "Total", "Paid", "Status"])
        self.table_hist.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_hist.setStyleSheet(style_manager.TABLE_STYLE)
        self.table_hist.setSortingEnabled(True)
        self.repeat_btn = QPushButton("🔄 Create Repeat Rental")
        self.repeat_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.repeat_btn.clicked.connect(lambda: self.repeat_requested.emit(self.customer_id))
        hist_lay.addWidget(self.table_hist); hist_lay.addWidget(self.repeat_btn)
        
        # 2. Payments
        self.tab_payments = QWidget()
        pay_lay = QVBoxLayout(self.tab_payments)
        self.table_pay = QTableWidget()
        self.table_pay.setColumnCount(4)
        self.table_pay.setHorizontalHeaderLabels(["Date", "Amount Paid", "Used For Rental", "Remaining"])
        self.table_pay.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_pay.setStyleSheet(style_manager.TABLE_STYLE)
        self.table_pay.setSortingEnabled(True)
        pay_lay.addWidget(self.table_pay)
        
        # 3. Documents
        self.tab_docs = QWidget()
        doc_lay = QVBoxLayout(self.tab_docs)
        self.table_docs = QTableWidget()
        self.table_docs.setColumnCount(3)
        self.table_docs.setHorizontalHeaderLabels(["Document Name", "Type", "Action"])
        self.table_docs.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_docs.setStyleSheet(style_manager.TABLE_STYLE)
        self.open_doc_btn = QPushButton("📁 Open Selected Document")
        self.open_doc_btn.setStyleSheet(style_manager.BTN_SECONDARY)
        self.open_doc_btn.clicked.connect(self.open_file)
        doc_lay.addWidget(self.table_docs); doc_lay.addWidget(self.open_doc_btn)

        # 4. Notes
        self.tab_notes = QWidget()
        notes_lay = QVBoxLayout(self.tab_notes)
        self.notes_txt = QLabel("No notes available.")
        self.notes_txt.setWordWrap(True)
        self.notes_txt.setStyleSheet("padding: 20px; font-style: italic; color: #4B5563; background: #F9FAFB; border-radius: 10px;")
        notes_lay.addWidget(self.notes_txt); notes_lay.addStretch()

        self.tabs.addTab(self.tab_history, "🕒 Rental History")
        self.tabs.addTab(self.tab_payments, "💰 Payment Ledger")
        self.tabs.addTab(self.tab_docs, "📂 Legal Documents")
        self.tabs.addTab(self.tab_notes, "📝 Profile Notes")
        
        self.content_lay.addWidget(self.tabs, 1)
        self.layout.addWidget(self.content)
        self.content.hide()

    def _create_info_row(self, label, value):
        lbl = QLabel(f"<font color='#6B7280'>{label}</font> &nbsp; <b>{value}</b>")
        lbl.setTextFormat(Qt.RichText)
        return lbl

    def open_file(self):
        sel = self.table_docs.currentRow()
        if sel < 0: return
        path = self.table_docs.item(sel, 2).data(Qt.UserRole)
        if path and os.path.exists(path):
            os.startfile(path)
        else:
            QMessageBox.warning(self, "Error", "File not found.")

    def set_customer(self, cid):
        self.customer_id = cid
        if not cid:
            self.content.hide(); self.placeholder.show(); return
        
        self.placeholder.hide(); self.content.show()
        
        # Load Main Data
        # id, name, cnic, phone, address, license_number, cnic_image_path, rating, city, reference, tags, notes
        res = database.execute_query("SELECT * FROM customers WHERE id=?", (cid,))[0]
        self.name_lbl.setText(res[1])
        
        # Risk Formatting
        status = res[7] or "Normal"
        status_colors = {"Good": "#10B981", "Normal": "#4F46E5", "Risky": "#F59E0B", "Blacklisted": "#EF4444"}
        scolor = status_colors.get(status, "#4F46E5")
        
        tag = res[10] or "New"
        tag_colors = {"VIP": {"bg": "#F5F3FF", "fg": "#7C3AED"}, "Regular": {"bg": "#EFF6FF", "fg": "#2563EB"}, "New": {"bg": "#ECFDF5", "fg": "#059669"}}
        tc = tag_colors.get(tag, tag_colors["New"])
        
        self.tag_lbl.setText(tag.upper())
        self.tag_lbl.setStyleSheet(f"padding: 4px 12px; border-radius: 12px; background: {tc['bg']}; color: {tc['fg']}; font-weight: bold; font-size: 11px;")
        
        self.cnic_lbl.setText(f"<font color='#6B7280'>🆔 CNIC:</font> &nbsp; <b>{res[2]}</b>")
        self.phone_lbl.setText(f"<font color='#6B7280'>📞 Phone:</font> &nbsp; <b>{res[3]}</b>")
        self.city_lbl.setText(f"<font color='#6B7280'>📍 City:</font> &nbsp; <b>{res[8] or '---'}</b>")
        self.license_lbl.setText(f"<font color='#6B7280'>🚗 License:</font> &nbsp; <b>{res[5] or '---'}</b>")
        self.ref_lbl.setText(f"<font color='#6B7280'>🤝 Reference:</font> &nbsp; <b>{res[9] or '---'}</b>")

        # Summary Calculations
        rentals = database.execute_query("SELECT id, start_date, total_rent, advance_payment, remaining_amount, payment_status, (SELECT name FROM cars WHERE id=car_id) FROM rentals WHERE customer_id=?", (cid,))
        total_paid = sum([r[3] for r in rentals])
        # Add payments from history
        p_hist = database.execute_query("SELECT ph.amount, ph.date, r.id, ph.remaining FROM payment_history ph JOIN rentals r ON ph.rental_id = r.id WHERE r.customer_id=?", (cid,))
        total_paid += sum([p[0] for p in p_hist])
        
        balance = sum([r[4] for r in rentals])
        
        self.card_rentals.update_val(str(len(rentals)))
        self.card_paid.update_val(f"Rs. {total_paid:,.0f}")
        self.card_balance.update_val(f"Rs. {balance:,.0f}")
        self.card_last.update_val(rentals[0][1] if rentals else "N/A")
        
        # Check for Overdue Rentals
        today = datetime.now().date().isoformat()
        overdue = [r for r in rentals if not r[5] == "Paid" and r[1] < today] # Basic check
        # Better check: end_date < today and not returned
        overdue_rentals = database.execute_query("SELECT id FROM rentals WHERE customer_id=? AND actual_return_date IS NULL AND end_date < ?", (cid, today))
        
        if balance > 0:
            self.alert_frame.show()
            self.alert_lbl.setText(f"⚠️ ALERT: Customer has a pending balance of Rs. {balance:,.0f}!")
        elif overdue_rentals:
            self.alert_frame.show()
            self.alert_lbl.setText(f"⏰ OVERDUE: This customer has {len(overdue_rentals)} overdue rental(s)!")
            self.alert_frame.setStyleSheet("background: #FFFBEB; border: 1px solid #F59E0B; border-radius: 10px; padding: 10px;")
        elif status == "Blacklisted":
            self.alert_frame.show()
            self.alert_lbl.setText(f"🚫 CRITICAL: This customer is BLACKLISTED!")
            self.alert_frame.setStyleSheet("background: #FEF2F2; border: 2px solid #EF4444; border-radius: 10px; padding: 10px;")
        else:
            self.alert_frame.hide()

        # Load Tabs
        self.table_hist.setRowCount(len(rentals))
        for i, r in enumerate(rentals):
            self.table_hist.setItem(i, 0, QTableWidgetItem(str(r[1])))
            self.table_hist.setItem(i, 1, QTableWidgetItem(str(r[6])))
            self.table_hist.setItem(i, 2, QTableWidgetItem(str(r[2]//1))) # total_days estimate
            self.table_hist.setItem(i, 3, QTableWidgetItem(f"Rs. {r[2]:,.0f}"))
            self.table_hist.setItem(i, 4, QTableWidgetItem(f"Rs. {r[3]:,.0f}"))
            ps = QTableWidgetItem(r[5])
            if r[5] == "Paid": ps.setForeground(QColor("#059669"))
            else: ps.setForeground(QColor("#DC2626"))
            self.table_hist.setItem(i, 5, ps)

        self.table_pay.setRowCount(len(p_hist))
        for i, p in enumerate(p_hist):
            self.table_pay.setItem(i, 0, QTableWidgetItem(str(p[1])))
            self.table_pay.setItem(i, 1, QTableWidgetItem(f"Rs. {p[0]:,.0f}"))
            self.table_pay.setItem(i, 2, QTableWidgetItem(f"Rental #{p[2]}"))
            self.table_pay.setItem(i, 3, QTableWidgetItem(f"Rs. {p[3]:,.0f}"))

        # Documents
        self.table_docs.setRowCount(0)
        if res[6]: # CNIC image
            row = self.table_docs.rowCount(); self.table_docs.insertRow(row)
            self.table_docs.setItem(row, 0, QTableWidgetItem("CNIC / ID Archive"))
            self.table_docs.setItem(row, 1, QTableWidgetItem("Image/ID"))
            it = QTableWidgetItem("View File")
            it.setData(Qt.UserRole, res[6])
            self.table_docs.setItem(row, 2, it)
        
        # Agreement files from rental_documents
        doc_res = database.execute_query("SELECT file_path, type FROM rental_documents WHERE rental_id IN (SELECT id FROM rentals WHERE customer_id=?)", (cid,))
        for d in doc_res:
            row = self.table_docs.rowCount(); self.table_docs.insertRow(row)
            self.table_docs.setItem(row, 0, QTableWidgetItem(os.path.basename(d[0])))
            self.table_docs.setItem(row, 1, QTableWidgetItem(d[1] or "Agreement"))
            it = QTableWidgetItem("Open Document")
            it.setData(Qt.UserRole, d[0])
            self.table_docs.setItem(row, 2, it)
            
        # Notes
        self.notes_txt.setText(res[11] if res[11] else "No internal notes or remarks recorded for this customer.")

class CustomersTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("👥 Customer Intelligence Module")
        title.setStyleSheet("font-size: 28px; font-weight: 800; color: #111827;")
        header.addWidget(title); header.addStretch()
        
        self.add_btn = QPushButton("+ Register New Customer")
        self.add_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.add_btn.clicked.connect(self.add_c)
        header.addWidget(self.add_btn)
        layout.addLayout(header)

        # Main Content Splitter
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setStyleSheet("QSplitter::handle { background: #E5E7EB; width: 1px; }")

        # --- Left Panel: List & Search ---
        left_panel = QWidget()
        left_lay = QVBoxLayout(left_panel)
        left_lay.setContentsMargins(0, 0, 10, 0)
        
        search_card = QFrame()
        search_card.setObjectName("card")
        search_card.setStyleSheet(style_manager.CARD_STYLE)
        s_lay = QVBoxLayout(search_card)
        s_lay.setContentsMargins(15, 15, 15, 15)
        
        self.sq = QLineEdit(); self.sq.setPlaceholderText("Search name, cnic..."); self.sq.textChanged.connect(self.load_data)
        
        filter_hbox = QHBoxLayout()
        self.status_filt = QComboBox()
        self.status_filt.addItems(["All Statuses", "Good", "Normal", "Risky", "Blacklisted"])
        self.status_filt.currentIndexChanged.connect(self.load_data)
        
        self.tag_filt = QComboBox()
        self.tag_filt.addItems(["All Tags", "New", "Regular", "VIP"])
        self.tag_filt.currentIndexChanged.connect(self.load_data)
        
        filter_hbox.addWidget(self.status_filt); filter_hbox.addWidget(self.tag_filt)
        
        s_lay.addWidget(QLabel("<b>Quick Search</b>"))
        s_lay.addWidget(self.sq)
        s_lay.addLayout(filter_hbox)
        
        left_lay.addWidget(search_card)
        
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet(f"""
            QListWidget {{ background: transparent; border: none; }}
            QListWidget::item {{ 
                background: white; border: 1px solid #E5E7EB; border-radius: 12px; 
                margin-bottom: 8px; padding: 15px; 
            }}
            QListWidget::item:selected {{ 
                background: #F5F3FF; border: 2px solid {style_manager.COLOR_PRIMARY}; 
            }}
        """)
        self.list_widget.currentRowChanged.connect(self.selection_changed)
        left_lay.addWidget(self.list_widget)
        
        # Action Buttons for List
        bt_lay = QHBoxLayout()
        self.ed = QPushButton("Edit"); self.ed.setStyleSheet(style_manager.BTN_SECONDARY); self.ed.clicked.connect(self.edit_c)
        self.dl = QPushButton("Delete"); self.dl.setStyleSheet(style_manager.BTN_DANGER); self.dl.clicked.connect(self.del_c)
        bt_lay.addWidget(self.ed); bt_lay.addWidget(self.dl)
        left_lay.addLayout(bt_lay)
        
        self.splitter.addWidget(left_panel)
        
        # --- Right Panel: Profile ---
        self.profile = CustomerProfile()
        self.splitter.addWidget(self.profile)
        self.splitter.setStretchFactor(1, 4)
        
        layout.addWidget(self.splitter)
        self.load_data()

    def selection_changed(self, row):
        if row < 0:
            self.profile.set_customer(None)
            return
        item = self.list_widget.item(row)
        cid = item.data(Qt.UserRole)
        self.profile.set_customer(cid)

    def add_c(self):
        if CustomerDialog(self).exec_(): self.load_data()

    def edit_c(self):
        row = self.list_widget.currentRow()
        if row < 0: return
        cid = self.list_widget.item(row).data(Qt.UserRole)
        res = database.execute_query("SELECT * FROM customers WHERE id=?", (cid,))[0]
        if CustomerDialog(self, res).exec_(): self.load_data()

    def del_c(self):
        row = self.list_widget.currentRow()
        if row < 0: return
        cid = self.list_widget.item(row).data(Qt.UserRole)
        if QMessageBox.question(self, "Security", "Confirm deletion of client profile?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            try: 
                database.execute_query("DELETE FROM customers WHERE id=?", (cid,), commit=True)
                self.load_data()
            except: 
                QMessageBox.critical(self, "Failed", "Client is actively linked to rental history.")

    def load_data(self):
        q = f"%{self.sq.text().strip()}%"
        status_f = self.status_filt.currentText()
        tag_f = self.tag_filt.currentText()
        
        query = "SELECT id, name, phone, rating, tags, cnic FROM customers WHERE (name LIKE ? OR cnic LIKE ? OR phone LIKE ?)"
        params = [q, q, q]
        
        if status_f != "All Statuses":
            query += " AND rating = ?"
            params.append(status_f)
        if tag_f != "All Tags":
            query += " AND tags = ?"
            params.append(tag_f)
            
        data = database.execute_query(query, tuple(params))
        
        self.list_widget.clear()
        for row in data:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, row[0])
            
            # Simple list display
            display_text = f"{row[1]}\n{row[5]}\n{row[2]}"
            item.setText(display_text)
            
            # Customizing based on status
            if row[3] == "Risky": item.setForeground(QColor("#B45309"))
            elif row[3] == "Blacklisted": item.setForeground(QColor("#B91C1C"))
            
            self.list_widget.addItem(item)
        
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)
        else:
            self.profile.set_customer(None)
