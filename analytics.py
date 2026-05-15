from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QLabel, QHeaderView, QFrame, QGridLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import database
import style_manager

class AnalyticsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)

        # Page header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_lbl = QLabel("📈  System Analytics & Performance")
        title_lbl.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addWidget(header_widget)

        # Grid for tables
        grid = QGridLayout()
        grid.setSpacing(16)
        
        # 1. Top Customers
        self.top_cust_table = QTableWidget()
        self.top_cust_table.setColumnCount(3)
        self.top_cust_table.setHorizontalHeaderLabels(["Customer", "Rentals", "Total Spent (Rs)"])
        grid.addWidget(self._create_card("🏆  Top Customers (By Value)", self.top_cust_table), 0, 0)
        
        # 2. Most Rented Cars
        self.top_cars_table = QTableWidget()
        self.top_cars_table.setColumnCount(3)
        self.top_cars_table.setHorizontalHeaderLabels(["Car", "Plate", "Times Rented"])
        grid.addWidget(self._create_card("⭐  Most Rented Cars", self.top_cars_table), 0, 1)
        
        # 3. Monthly Trends
        self.monthly_table = QTableWidget()
        self.monthly_table.setColumnCount(3)
        self.monthly_table.setHorizontalHeaderLabels(["Month", "Total Rentals", "Revenue (Rs)"])
        grid.addWidget(self._create_card("📊  Monthly Revenue Trends", self.monthly_table), 1, 0, 1, 2)
        
        # Table styles
        table_style = style_manager.TABLE_STYLE + """
            QTableWidget::item { padding: 8px 12px; }
            QHeaderView::section { padding: 8px; font-size: 11px; }
        """
        for tbl in [self.top_cust_table, self.top_cars_table, self.monthly_table]:
            tbl.setStyleSheet(table_style)
            tbl.verticalHeader().setVisible(False)
            tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            tbl.setSelectionBehavior(QTableWidget.SelectRows)
            tbl.setEditTriggers(QTableWidget.NoEditTriggers)
            tbl.setAlternatingRowColors(True)

        layout.addLayout(grid, 1)
        self.load_data()
        
    def _create_card(self, title, widget):
        frame = QFrame()
        frame.setObjectName("card")
        frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(frame)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(15, 15, 15, 15)
        lay.setSpacing(12)
        
        lbl = QLabel(title.upper())
        lbl.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {style_manager.COLOR_TEXT_MUTED}; background: transparent; border: none;")
        lay.addWidget(lbl)
        lay.addWidget(widget)
        return frame

    def load_data(self):
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            # Top Customers
            cursor.execute("""
                SELECT c.name, COUNT(r.id), SUM(r.total_rent)
                FROM customers c
                LEFT JOIN rentals r ON c.id = r.customer_id
                GROUP BY c.id ORDER BY SUM(r.total_rent) DESC LIMIT 10
            """)
            cust_data = cursor.fetchall()
            self.top_cust_table.setRowCount(len(cust_data))
            for row, d in enumerate(cust_data):
                self.top_cust_table.setItem(row, 0, QTableWidgetItem(str(d[0])))
                self.top_cust_table.setItem(row, 1, QTableWidgetItem(str(d[1] or 0)))
                self.top_cust_table.setItem(row, 2, QTableWidgetItem(f"{d[2] or 0:,.2f}"))
                
            # Top Cars
            cursor.execute("""
                SELECT c.name, c.number_plate, COUNT(r.id)
                FROM cars c
                LEFT JOIN rentals r ON c.id = r.car_id
                GROUP BY c.id ORDER BY COUNT(r.id) DESC LIMIT 10
            """)
            cars_data = cursor.fetchall()
            self.top_cars_table.setRowCount(len(cars_data))
            for row, d in enumerate(cars_data):
                self.top_cars_table.setItem(row, 0, QTableWidgetItem(str(d[0])))
                self.top_cars_table.setItem(row, 1, QTableWidgetItem(str(d[1])))
                self.top_cars_table.setItem(row, 2, QTableWidgetItem(str(d[2] or 0)))
                
            # Monthly Trends
            cursor.execute("""
                SELECT substr(start_date, 1, 7) as month, COUNT(id), SUM(advance_payment)
                FROM rentals GROUP BY month ORDER BY month DESC LIMIT 12
            """)
            monthly_data = cursor.fetchall()
            self.monthly_table.setRowCount(len(monthly_data))
            for row, d in enumerate(monthly_data):
                self.monthly_table.setItem(row, 0, QTableWidgetItem(str(d[0])))
                self.monthly_table.setItem(row, 1, QTableWidgetItem(str(d[1] or 0)))
                self.monthly_table.setItem(row, 2, QTableWidgetItem(f"{d[2] or 0:,.2f}"))
        except Exception as e:
            print("Analytics Error:", e)
        finally:
            conn.close()
