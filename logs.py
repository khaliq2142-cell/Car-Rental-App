from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QComboBox, QDateEdit, QHeaderView, QFrame)
from PyQt5.QtCore import Qt, QDate
import database
import style_manager

class LogsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)

        # Page header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_lbl = QLabel("📜  System Activity Logs")
        title_lbl.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addWidget(header_widget)
        
        # Filters Card
        filter_card = QFrame()
        filter_card.setObjectName("card")
        filter_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(filter_card)
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.setContentsMargins(15, 12, 15, 12)
        filter_layout.setSpacing(15)
        
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-7))
        
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        
        self.user_filter = QComboBox()
        self.user_filter.setFixedHeight(40)
        self.user_filter.addItem("All Users", None)
        for u in database.execute_query("SELECT id, username FROM users"):
            self.user_filter.addItem(u[1], u[0])
            
        self.action_filter = QLineEdit()
        self.action_filter.setPlaceholderText("Search actions...")
        self.action_filter.setFixedHeight(40)
        
        self.filter_btn = QPushButton("Apply")
        self.filter_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.filter_btn.setFixedWidth(100)
        self.filter_btn.clicked.connect(self.load_data)
        
        filter_layout.addWidget(QLabel("From:"))
        filter_layout.addWidget(self.start_date)
        filter_layout.addWidget(QLabel("To:"))
        filter_layout.addWidget(self.end_date)
        filter_layout.addWidget(self.user_filter)
        filter_layout.addWidget(self.action_filter, 1)
        filter_layout.addWidget(self.filter_btn)
        
        layout.addWidget(filter_card)
        
        # Table wrapped in Card
        table_card = QFrame()
        table_card.setObjectName("card")
        table_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(table_card)
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(1, 1, 1, 1)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(style_manager.TABLE_STYLE)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "User", "Action", "Timestamp"])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        
        table_layout.addWidget(self.table)
        layout.addWidget(table_card, 1)
        
        self.load_data()
        
    def load_data(self):
        s_date = self.start_date.date().toString(Qt.ISODate) + " 00:00:00"
        e_date = self.end_date.date().toString(Qt.ISODate) + " 23:59:59"
        
        u_id = self.user_filter.itemData(self.user_filter.currentIndex())
        action_q = f"%{self.action_filter.text()}%"
        
        query = """
            SELECT l.id, u.username, l.action, l.timestamp
            FROM activity_logs l
            JOIN users u ON l.user_id = u.id
            WHERE l.timestamp >= ? AND l.timestamp <= ? AND l.action LIKE ?
        """
        params = [s_date, e_date, action_q]
        
        if u_id:
            query += " AND l.user_id = ?"
            params.append(u_id)
            
        query += " ORDER BY l.id DESC"
        
        data = database.execute_query(query, tuple(params))
        self.table.setRowCount(len(data))
        for row, log in enumerate(data):
            for col, item in enumerate(log):
                self.table.setItem(row, col, QTableWidgetItem(str(item) if item else ""))
