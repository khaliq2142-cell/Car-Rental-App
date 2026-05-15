import sys
import database
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QListWidget, QStackedWidget, QLabel,
    QPushButton, QDialog, QSizePolicy, QFrame, QSpacerItem,
    QListWidgetItem, QMessageBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QKeySequence

from dashboard import DashboardTab
from customers import CustomersTab
from cars import CarsTab
from rentals import RentalsTab
from expenses import ExpensesTab
from reports import ReportsTab
from maintenance_tab import MaintenanceTab
from users_auth import UsersTab
from settings_tab import SettingsTab
from agreements import AgreementsTab
from car_performance_tab import CarPerformanceTab

from auth import LoginDialog, ChangePasswordDialog, logout, get_current_role, get_current_user
import style_manager

BUSINESS_NAME = "Al Abbas Rent A Car"

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{BUSINESS_NAME} – Professional Executive Suite")
        self.resize(1550, 980)
        self.setMinimumSize(1300, 900)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── Premium Sidebar ──────────────────────────────────────────────────
        sidebar_container = QWidget()
        sidebar_container.setObjectName("sidebar_container")
        sidebar_container.setFixedWidth(280)
        sidebar_container.setStyleSheet(style_manager.SIDEBAR_STYLE)
        
        sidebar_vbox = QVBoxLayout(sidebar_container)
        sidebar_vbox.setContentsMargins(0, 0, 0, 0)
        sidebar_vbox.setSpacing(0)

        # Brand Header
        brand_widget = QWidget()
        brand_widget.setFixedHeight(120)
        brand_layout = QVBoxLayout(brand_widget)
        brand_layout.setContentsMargins(28, 40, 20, 10)
        
        brand_lbl = QLabel(BUSINESS_NAME.upper())
        brand_lbl.setObjectName("brand_lbl")
        brand_lbl.setWordWrap(True)
        
        brand_layout.addWidget(brand_lbl)
        brand_layout.addStretch()
        sidebar_vbox.addWidget(brand_widget)

        # Navigation List
        self.sidebar = QListWidget()
        self.sidebar.setObjectName("nav_list")
        self.sidebar.setFocusPolicy(Qt.NoFocus)
        self.sidebar.setStyleSheet(style_manager.SIDEBAR_STYLE)
        self.sidebar.setIconSize(QSize(20, 20))
        
        self._sidebar_mapping = []
        
        def add_category(name):
            cat = QLabel(name)
            cat.setObjectName("category_header")
            cat.setStyleSheet(style_manager.CATEGORY_HEADER_STYLE)
            item = QListWidgetItem()
            item.setFlags(Qt.NoItemFlags)
            self.sidebar.addItem(item)
            self.sidebar.setItemWidget(item, cat)
            self._sidebar_mapping.append(-1)
        
        def add_item(label, idx):
            item = QListWidgetItem(label)
            self.sidebar.addItem(item)
            self._sidebar_mapping.append(idx)
            
        def add_divider():
            div = QFrame()
            div.setObjectName("divider")
            div.setFrameShape(QFrame.HLine)
            div.setFrameShadow(QFrame.Plain)
            item = QListWidgetItem()
            item.setFlags(Qt.NoItemFlags)
            self.sidebar.addItem(item)
            self.sidebar.setItemWidget(item, div)
            self._sidebar_mapping.append(-1)

        # Sections strictly requested: Dashboard, Customers, Vehicles, Rentals, Payments, Expenses, Fuel, Maintenance, Reports, Settings, Users, Agreements
        # Grouped with dividers
        add_category("OVERVIEW")
        add_item("🏠 Dashboard", 0)
        add_divider()
        
        add_category("MANAGEMENT")
        add_item("👥 Customers", 1)
        add_item("🚗 Vehicles", 2)
        add_item("🔑 Rentals", 3)
        add_item("📄 Agreements", 11)
        add_divider()
        
        add_category("FINANCIALS")
        add_item("💳 Payments", 4)
        add_item("💸 Expenses", 5)
        add_item("⛽ Fuel", 6)
        add_item("🔧 Maintenance", 7)
        add_divider()
        
        add_category("SYSTEM")
        add_item("📊 Reports", 8)
        add_item("⚙️ Settings", 9)
        add_item("👤 Users", 10)

        sidebar_vbox.addWidget(self.sidebar, 1)

        # Logout Area
        logout_container = QWidget()
        logout_layout = QVBoxLayout(logout_container)
        logout_layout.setContentsMargins(28, 10, 28, 40)
        logout_btn = QPushButton(" ⏻ Logout Session")
        logout_btn.setFixedHeight(50)
        logout_btn.setStyleSheet(style_manager.BTN_DANGER)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.clicked.connect(self._process_logout)
        logout_layout.addWidget(logout_btn)
        sidebar_vbox.addWidget(logout_container)

        main_layout.addWidget(sidebar_container)

        # ── Main Content Area Right ────────────────────────────────────────────────
        right_panel = QWidget()
        right_panel.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        
        # Top Header exactly as requested
        top_header = QWidget()
        top_header.setFixedHeight(80)
        top_header.setStyleSheet(f"background-color: {style_manager.COLOR_WHITE}; border-bottom: 1px solid {style_manager.COLOR_BORDER};")
        th_lay = QHBoxLayout(top_header)
        th_lay.setContentsMargins(32, 0, 32, 0)
        
        self.page_title_lbl = QLabel("Dashboard")
        self.page_title_lbl.setStyleSheet("font-size: 24px; font-weight: 800; color: #111827; border: none;")
        th_lay.addWidget(self.page_title_lbl)
        
        th_lay.addStretch()
        
        role = get_current_role()
        user = get_current_user()
        user_str = f"👤 {user['username'].capitalize()} ({role})" if user else "👤 Admin"
        user_profile = QLabel(user_str)
        user_profile.setStyleSheet("font-size: 15px; font-weight: 600; color: #374151; border: none; padding: 8px 16px; background: #F3F4F6; border-radius: 8px;")
        th_lay.addWidget(user_profile)
        
        right_layout.addWidget(top_header)

        self.stacked = QStackedWidget()
        right_layout.addWidget(self.stacked, 1)
        main_layout.addWidget(right_panel, 1)

        # Page Initializations
        self.page_dashboard = DashboardTab()       # 0
        self.page_customers = CustomersTab()       # 1
        self.page_cars      = CarsTab()            # 2
        self.page_rentals   = RentalsTab()         # 3
        self.page_payments  = QWidget()            # 4 (Placeholder)
        self.page_expenses  = ExpensesTab()        # 5
        self.page_fuel      = CarPerformanceTab()  # 6
        self.page_maint     = MaintenanceTab()     # 7
        self.page_reports   = ReportsTab()         # 8
        self.page_settings  = SettingsTab()        # 9
        self.page_users     = UsersTab()           # 10
        self.page_agreements = AgreementsTab()     # 11

        pages = [
            self.page_dashboard, self.page_customers, self.page_cars, self.page_rentals,
            self.page_payments, self.page_expenses, self.page_fuel, self.page_maint,
            self.page_reports, self.page_settings, self.page_users, self.page_agreements
        ]
        
        for p in pages:
            if p: self.stacked.addWidget(p)
            else: self.stacked.addWidget(QWidget())

        self.sidebar.currentRowChanged.connect(self._navigate)
        self.sidebar.setCurrentRow(1) # Start on Overview
        
        # Connect Signals for Cross-Tab Operation
        self.page_customers.profile.repeat_requested.connect(self._handle_repeat_rental)

    def _navigate(self, row):
        if row < 0 or row >= len(self._sidebar_mapping): return
        idx = self._sidebar_mapping[row]
        if idx < 0: return 
        
        # Update Header Title strictly
        titles = {
            0: "Dashboard", 1: "Customers", 2: "Vehicles", 3: "Rentals",
            4: "Payments", 5: "Expenses", 6: "Fuel", 7: "Maintenance",
            8: "Reports", 9: "Settings", 10: "Users", 11: "Agreements"
        }
        self.page_title_lbl.setText(titles.get(idx, "Dashboard"))
        
        style_manager.animate_page_transition(self.stacked, idx)
        
        # Synchronized Data Refreshing
        refresh_methods = {
            0: self.page_dashboard.refresh_stats,
            1: self.page_customers.load_data,
            2: self.page_cars.load_data,
            3: self.page_rentals.load_data,
            5: self.page_expenses.load_data,
            6: self.page_fuel.load_data,
            7: self.page_maint.load_data,
            8: self.page_reports.generate_report,
            9: self.page_settings.load_settings,
            10: self.page_users.load_data,
            11: self.page_agreements.refresh_rentals
        }
        if idx in refresh_methods:
            try: refresh_methods[idx]()
            except: pass

    def _handle_repeat_rental(self, cid):
        row = -1
        for r, target in enumerate(self._sidebar_mapping):
            if target == 3:
                row = r
                break
        if row >= 0:
            self.sidebar.setCurrentRow(row)
            self.page_rentals.add_r(customer_id=cid)

    def _process_logout(self):
        if QMessageBox.question(self, "Logout", "Are you sure you want to end this session?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            logout()
            self.close()

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(style_manager.GLOBAL_STYLE)
    database.initialize_db()
    
    while True:
        login = LoginDialog()
        if login.exec_() != QDialog.Accepted: break
        
        user = get_current_user()
        if user and user.get('must_change_password'):
            if ChangePasswordDialog(force=True).exec_() != QDialog.Accepted: continue
        
        win = MainWindow()
        win.showMaximized()
        if app.exec_() != 0: break
        if get_current_user() is None: continue
        else: break
    sys.exit(0)

if __name__ == "__main__":
    main()
