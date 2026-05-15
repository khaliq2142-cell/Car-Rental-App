import sqlite3
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QHeaderView,
                             QFrame, QGridLayout, QScrollArea)
from PyQt5.QtCore import Qt
import database
import style_manager

class CarPerformanceTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)
        
        header = QHBoxLayout()
        title = QLabel("📈  Vehicle Performance & Profitability")
        title.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # Overview Stats
        stats_grid = QGridLayout()
        self.top_performer = QLabel("Best Performer: N/A")
        self.top_performer.setStyleSheet(f"background: white; border-radius: 12px; padding: 20px; font-weight: bold; font-size: 16px; border-left: 5px solid {style_manager.COLOR_SUCCESS};")
        style_manager.apply_shadow(self.top_performer)
        
        self.total_fleet_prof = QLabel("Total Fleet Profit: Rs. 0.0")
        self.total_fleet_prof.setStyleSheet(f"background: white; border-radius: 12px; padding: 20px; font-weight: bold; font-size: 16px; border-left: 5px solid {style_manager.COLOR_PRIMARY};")
        style_manager.apply_shadow(self.total_fleet_prof)

        stats_grid.addWidget(self.top_performer, 0, 0)
        stats_grid.addWidget(self.total_fleet_prof, 0, 1)
        layout.addLayout(stats_grid)

        # Table
        table_card = QFrame()
        table_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(table_card)
        t_lay = QVBoxLayout(table_card)
        t_lay.setContentsMargins(1, 1, 1, 1)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(style_manager.TABLE_STYLE)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Vehicle Name", "Plate", "Total Income", "Total Expenses", "Net Profit"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        t_lay.addWidget(self.table)
        layout.addWidget(table_card, 1)

        self.load_data()

    def load_data(self):
        cars = database.get_all_cars()
        self.table.setRowCount(len(cars))
        
        total_fleet_profit = 0
        best_car = ""
        max_profit = -999999
        
        for r, car in enumerate(cars):
            car_id = car[0]
            # Calculate Income (from rentals)
            income_res = database.execute_query("SELECT SUM(amount) FROM payment_history ph JOIN rentals r ON ph.rental_id = r.id WHERE r.car_id = ?", (car_id,))
            income = income_res[0][0] or 0.0
            
            # Calculate Expenses (from expenses and maintenance)
            exp_res = database.execute_query("SELECT SUM(amount) FROM expenses WHERE car_id = ?", (car_id,))
            exp1 = exp_res[0][0] or 0.0
            
            maint_res = database.execute_query("SELECT SUM(cost) FROM maintenance WHERE car_id = ?", (car_id,))
            exp2 = maint_res[0][0] or 0.0
            
            total_exp = exp1 + exp2
            net_profit = income - total_exp
            
            total_fleet_profit += net_profit
            if net_profit > max_profit:
                max_profit = net_profit
                best_car = f"{car[1]} ({car[3]})"
            
            self.table.setItem(r, 0, QTableWidgetItem(str(car_id)))
            self.table.setItem(r, 1, QTableWidgetItem(car[1]))
            self.table.setItem(r, 2, QTableWidgetItem(car[3]))
            self.table.setItem(r, 3, QTableWidgetItem(f"Rs. {income:,.2f}"))
            self.table.setItem(r, 4, QTableWidgetItem(f"Rs. {total_exp:,.2f}"))
            
            prof_item = QTableWidgetItem(f"Rs. {net_profit:,.2f}")
            prof_item.setForeground(Qt.green if net_profit >= 0 else Qt.red)
            prof_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.table.setItem(r, 5, prof_item)
            
        self.total_fleet_prof.setText(f"Total Fleet Profit: Rs. {total_fleet_profit:,.2f}")
        self.top_performer.setText(f"Best Performer: {best_car} (Rs. {max_profit:,.0f})")

from PyQt5.QtGui import QFont
