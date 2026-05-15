from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem, QHBoxLayout, QFrame)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QColor, QFont
import database
import style_manager

class AlertsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)

        # Page header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_lbl = QLabel("🔔  System Alerts & Notifications")
        title_lbl.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addWidget(header_widget)
        
        # Grid/Columns for alerts
        cols_container = QWidget()
        cols_layout = QHBoxLayout(cols_container)
        cols_layout.setContentsMargins(0, 0, 0, 0)
        cols_layout.setSpacing(16)
        
        # 1. Overdue Rentals Column
        self.overdue_list = QListWidget()
        cols_layout.addWidget(self._create_alert_card("Overdue Rentals", "🚨", style_manager.COLOR_DANGER, self.overdue_list))
        
        # 2. Nearing Return Column
        self.nearing_list = QListWidget()
        cols_layout.addWidget(self._create_alert_card("Returning Soon", "📅", style_manager.COLOR_WARNING, self.nearing_list))
        
        # 3. Pending Payments Column
        self.pending_list = QListWidget()
        cols_layout.addWidget(self._create_alert_card("Pending Payments", "💰", style_manager.COLOR_PRIMARY, self.pending_list))
        
        layout.addWidget(cols_container, 1)
        
        # Styling for QListWidget
        list_style = f"""
            QListWidget {{
                background: white;
                border: none;
                outline: none;
                border-radius: 8px;
                padding: 5px;
            }}
            QListWidget::item {{
                padding: 12px;
                border-bottom: 1px solid {style_manager.COLOR_BORDER};
                border-radius: 4px;
                margin-bottom: 2px;
            }}
            QListWidget::item:hover {{
                background-color: #F8F9FA;
            }}
        """
        self.overdue_list.setStyleSheet(list_style)
        self.nearing_list.setStyleSheet(list_style)
        self.pending_list.setStyleSheet(list_style)
        
        self.refresh_alerts()
        
    def _create_alert_card(self, title, icon, color, list_widget):
        frame = QFrame()
        frame.setObjectName("card")
        frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(frame)
        
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(15, 15, 15, 15)
        lay.setSpacing(10)
        
        head = QHBoxLayout()
        ico = QLabel(icon)
        ico.setStyleSheet(f"font-size: 20px; color: {color}; background: transparent; border: none;")
        lbl = QLabel(title.upper())
        lbl.setStyleSheet(f"font-size: 13px; font-weight: bold; color: {style_manager.COLOR_TEXT_MUTED}; background: transparent; border: none;")
        head.addWidget(ico)
        head.addWidget(lbl)
        head.addStretch()
        
        lay.addLayout(head)
        lay.addWidget(list_widget)
        return frame

    def refresh_alerts(self):
        self.overdue_list.clear()
        self.nearing_list.clear()
        self.pending_list.clear()
        
        today = QDate.currentDate()
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            
            # Fetch pending payments
            cursor.execute("""
                SELECT c.name, cr.number_plate, r.remaining_amount
                FROM rentals r
                JOIN customers c ON r.customer_id = c.id
                JOIN cars cr ON r.car_id = cr.id
                WHERE r.remaining_amount > 0 AND r.actual_return_date IS NULL
            """)
            for row in cursor.fetchall():
                item = QListWidgetItem(f"👤 {row[0]}\n🚗 {row[1]} • Bal: Rs. {row[2]:,.0f}")
                self.pending_list.addItem(item)
                
            # Fetch active rentals
            cursor.execute("""
                SELECT r.id, c.name, cr.number_plate, r.end_date
                FROM rentals r
                JOIN customers c ON r.customer_id = c.id
                JOIN cars cr ON r.car_id = cr.id
                WHERE r.actual_return_date IS NULL
            """)
            active_rentals = cursor.fetchall()
            
            for row in active_rentals:
                r_id, c_name, plate, end_date_str = row
                exp_date = QDate.fromString(end_date_str, Qt.ISODate)
                days_diff = today.daysTo(exp_date)
                
                if days_diff < 0:
                    item = QListWidgetItem(f"👤 {c_name}\n🚗 {plate} • Expired {abs(days_diff)}d ago")
                    item.setForeground(QColor(style_manager.COLOR_DANGER))
                    self.overdue_list.addItem(item)
                elif 0 <= days_diff <= 2:
                    tag = "Today" if days_diff == 0 else f"in {days_diff}d"
                    item = QListWidgetItem(f"👤 {c_name}\n🚗 {plate} • Due {tag}")
                    self.nearing_list.addItem(item)
                
        except Exception as e:
            print("Alerts Error:", e)
        finally:
            conn.close()
