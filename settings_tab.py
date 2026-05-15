from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QLineEdit, QMessageBox, QComboBox, QFrame)
from PyQt5.QtCore import Qt
import database
import auth
import style_manager

class SettingsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        style_manager.set_modern_layout(layout)

        # Page header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_lbl = QLabel("⚙️  Application Settings")
        title_lbl.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {style_manager.COLOR_TEXT};")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addWidget(header_widget)

        # Settings Card
        settings_card = QFrame()
        settings_card.setObjectName("card")
        settings_card.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(settings_card)
        card_layout = QVBoxLayout(settings_card)
        card_layout.setContentsMargins(30, 30, 30, 30)
        card_layout.setSpacing(20)
        
        # Section titles
        business_title = QLabel("Business Information")
        business_title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};")
        card_layout.addWidget(business_title)
        
        self.biz_name = QLineEdit()
        self.biz_phone = QLineEdit()
        self.biz_address = QLineEdit()
        
        card_layout.addWidget(style_manager.create_form_row("Business Name", self.biz_name))
        card_layout.addWidget(style_manager.create_form_row("Contact Phone", self.biz_phone))
        card_layout.addWidget(style_manager.create_form_row("Address", self.biz_address))
        
        card_layout.addSpacing(10)
        
        fee_title = QLabel("Default Fees")
        fee_title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};")
        card_layout.addWidget(fee_title)
        
        self.late_fee = QLineEdit()
        self.late_fee.setPlaceholderText("0.0")
        card_layout.addWidget(style_manager.create_form_row("Default Late Fee (per day)", self.late_fee))
        
        card_layout.addSpacing(10)
        
        integrations_title = QLabel("Optional Integrations")
        integrations_title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {style_manager.COLOR_PRIMARY};")
        card_layout.addWidget(integrations_title)

        self.wa_notify_toggle = QComboBox()
        self.wa_notify_toggle.addItems(["Disabled", "Enabled"])
        card_layout.addWidget(style_manager.create_form_row("WhatsApp Notifications", self.wa_notify_toggle))
        
        self.cloud_sync = QComboBox()
        self.cloud_sync.addItems(["Disabled", "Enabled (Daily)"])
        card_layout.addWidget(style_manager.create_form_row("Cloud Backup Sync", self.cloud_sync))
        
        card_layout.addSpacing(20)
        
        # Save button in card
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save Settings")
        self.save_btn.setStyleSheet(style_manager.BTN_PRIMARY)
        self.save_btn.setFixedWidth(200)
        self.save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(self.save_btn)
        card_layout.addLayout(btn_layout)
        
        layout.addWidget(settings_card)
        layout.addStretch()
        
        self.load_settings()
        
    def load_settings(self):
        self.biz_name.setText(database.get_setting("business_name", "Al Abbas Rent A Car"))
        self.biz_phone.setText(database.get_setting("business_phone", "0300-1234567"))
        self.biz_address.setText(database.get_setting("business_address", "Karachi, Pakistan"))
        self.late_fee.setText(database.get_setting("default_late_fee", "2000.0"))
        
        wa = database.get_setting("wa_notifications", "Disabled")
        idx_wa = self.wa_notify_toggle.findText(wa)
        if idx_wa >= 0: self.wa_notify_toggle.setCurrentIndex(idx_wa)
        
        cloud = database.get_setting("cloud_backup", "Disabled")
        idx_cloud = self.cloud_sync.findText(cloud)
        if idx_cloud >= 0: self.cloud_sync.setCurrentIndex(idx_cloud)
        
    def save_settings(self):
        try:
            database.save_setting("business_name", self.biz_name.text().strip())
            database.save_setting("business_phone", self.biz_phone.text().strip())
            database.save_setting("business_address", self.biz_address.text().strip())
            database.save_setting("default_late_fee", self.late_fee.text().strip())
            database.save_setting("wa_notifications", self.wa_notify_toggle.currentText())
            database.save_setting("cloud_backup", self.cloud_sync.currentText())
            
            QMessageBox.information(self, "Success", "Settings saved successfully.")
            auth.log_activity("Updated Application Settings")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings: {str(e)}")
