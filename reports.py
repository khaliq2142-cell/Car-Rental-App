from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QLabel, QComboBox, QPushButton, 
                             QHeaderView, QFrame, QGridLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
import database
import style_manager
from datetime import datetime

class ReportsTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self); style_manager.set_modern_layout(layout)
        
        # Header
        header = QHBoxLayout(); title = QLabel("📉  Financial Performance Analytics"); title.setStyleSheet("font-size: 26px; font-weight: bold;")
        header.addWidget(title); header.addStretch()
        layout.addLayout(header)

        # Filters
        filter_card = QFrame(); filter_card.setObjectName("card"); filter_card.setStyleSheet(style_manager.CARD_STYLE); style_manager.apply_shadow(filter_card)
        f_lay = QHBoxLayout(filter_card); f_lay.setContentsMargins(20, 15, 20, 15)
        
        self.month_sel = QComboBox(); self.month_sel.addItems(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])
        self.year_sel = QComboBox(); self.year_sel.addItems([str(y) for y in range(2024, 2031)])
        # Set current month/year
        self.month_sel.setCurrentIndex(datetime.now().month - 1)
        self.year_sel.setCurrentText(str(datetime.now().year))
        
        self.gen_btn = QPushButton("🚀 Generate Data Report"); self.gen_btn.setStyleSheet(style_manager.BTN_PRIMARY); self.gen_btn.clicked.connect(self.generate_report)
        f_lay.addWidget(QLabel("SELECT MONTHLY PERIOD:")); f_lay.addWidget(self.month_sel); f_lay.addWidget(self.year_sel); f_lay.addWidget(self.gen_btn)
        layout.addWidget(filter_card)

        # Summary Cards
        stats_hbox = QHBoxLayout(); stats_hbox.setSpacing(20)
        self.inc_box = self._create_sum_card("Total Income", style_manager.COLOR_SUCCESS)
        self.exp_box = self._create_sum_card("Total Expenses", style_manager.COLOR_DANGER)
        self.net_box = self._create_sum_card("Net Business Profit", style_manager.COLOR_PURPLE)
        stats_hbox.addWidget(self.inc_box); stats_hbox.addWidget(self.exp_box); stats_hbox.addWidget(self.net_box)
        layout.addLayout(stats_hbox)

        # Main Data Hub (Detailed Ledger)
        self.table = QTableWidget(); self.table.setStyleSheet(style_manager.TABLE_STYLE); self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Date", "Transactional Details", "Category", "Debit/Credit", "Closing Impact"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)
        
        self.generate_report()

    def _create_sum_card(self, title, color):
        f = QFrame(); f.setObjectName("card"); f.setStyleSheet(f"QFrame#card {{ background: white; border-radius: 12px; border-top: 4px solid {color}; }}"); style_manager.apply_shadow(f)
        l = QVBoxLayout(f); l.addWidget(QLabel(title.upper())); val = QLabel("Rs. 0.00"); val.setStyleSheet(f"font-size: 24px; font-weight: 700; color: {color};")
        l.addWidget(val); f.val_lbl = val; return f

    def generate_report(self):
        m = self.month_sel.currentIndex() + 1; y = self.year_sel.currentText()
        period = f"{y}-{m:02d}%"
        
        inc_data = database.execute_query("SELECT date, 'Rental Payment Recieved', 'Rental', amount FROM payment_history WHERE date LIKE ?", (period,))
        exp_data = database.execute_query("SELECT date, title, category, amount FROM expenses WHERE date LIKE ?", (period,))
        
        combined = []
        for r in inc_data: combined.append((r[0], r[1], r[2], float(r[3]), 'INC'))
        for r in exp_data: combined.append((r[0], r[1], r[2], float(r[3]), 'EXP'))
        combined.sort(key=lambda x: x[0], reverse=True)
        
        t_inc = sum(r[3] for r in combined if r[4] == 'INC')
        t_exp = sum(r[3] for r in combined if r[4] == 'EXP')
        
        self.inc_box.val_lbl.setText(f"Rs. {t_inc:,.0f}")
        self.exp_box.val_lbl.setText(f"Rs. {t_exp:,.0f}")
        self.net_box.val_lbl.setText(f"Rs. {t_inc-t_exp:,.0f}")
        
        self.table.setRowCount(len(combined))
        for r, row in enumerate(combined):
            for c in range(5):
                if c < 3: txt = str(row[c])
                elif c == 3: txt = f"Rs. {row[3]:,.2f}"
                else: txt = "+" if row[4] == 'INC' else "-"
                
                item = QTableWidgetItem(txt)
                if row[4] == 'EXP': item.setForeground(Qt.red)
                else: item.setForeground(Qt.green)
                if c == 4: item.setFont(QFont("Segoe UI", 12, QFont.Bold))
                self.table.setItem(r, c, item)
