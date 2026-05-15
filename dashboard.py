import sqlite3
import os
from datetime import datetime, timedelta
import random

import matplotlib
matplotlib.use("Qt5Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QGridLayout, QSizePolicy, QScrollArea, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, pyqtProperty, pyqtSignal, QEasingCurve, QSize
from PyQt5.QtGui import QColor, QFont, QIcon

import database
import style_manager

class StatCard(QFrame):
    def __init__(self, title, val, subtext, icon_text):
        super().__init__()
        self.setObjectName("stat_card")
        self.setStyleSheet("QFrame#stat_card { background: white; border-radius: 12px; }")
        style_manager.apply_shadow(self, blur=15, offset_y=4, color=QColor(0,0,0,15))
        
        lay = QHBoxLayout(self)
        lay.setContentsMargins(24, 24, 24, 24)
        
        left_lay = QVBoxLayout()
        left_lay.setSpacing(8)
        
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("color: #6B7280; font-size: 13px; font-weight: 600; font-family: 'Inter', sans-serif;")
        
        v_lbl = QLabel(val)
        v_lbl.setStyleSheet("color: #111827; font-size: 32px; font-weight: 800; font-family: 'Inter', sans-serif;")
        
        s_lbl = QLabel(subtext)
        s_lbl.setStyleSheet("color: #10B981; font-size: 12px; font-weight: 600; font-family: 'Inter', sans-serif;")
        
        left_lay.addWidget(t_lbl)
        left_lay.addWidget(v_lbl)
        left_lay.addWidget(s_lbl)
        left_lay.addStretch()
        
        lay.addLayout(left_lay)
        lay.addStretch()
        
        i_lbl = QLabel(icon_text)
        i_lbl.setStyleSheet("font-size: 36px; background: transparent;")
        i_lbl.setAlignment(Qt.AlignTop | Qt.AlignRight)
        lay.addWidget(i_lbl, alignment=Qt.AlignTop)

class DashboardTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: {style_manager.COLOR_BG};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; } QWidget { background: transparent; }")
        
        cont = QWidget()
        vbox = QVBoxLayout(cont)
        vbox.setSpacing(24)
        vbox.setContentsMargins(0,0,0,0)
        
        # --- TOP CARDS (4) ---
        row1 = QHBoxLayout()
        row1.setSpacing(24)
        self.c1 = StatCard("Total Vehicles", "124", "↑ 2 this week", "🚗")
        self.c2 = StatCard("Active Rentals", "86", "↑ 72% utilization", "🔑")
        self.c3 = StatCard("Total Revenue", "$45,231", "↑ 14% vs last month", "💰")
        self.c4 = StatCard("New Customers", "42", "↑ 5 this week", "👥")
        
        for c in [self.c1, self.c2, self.c3, self.c4]:
            row1.addWidget(c)
        vbox.addLayout(row1)
        
        # --- GRAPHS SECTION ---
        row2 = QHBoxLayout()
        row2.setSpacing(24)
        
        # Left Graph (Line Chart - 2/3 width)
        g_left = QFrame()
        g_left.setObjectName("card")
        g_left.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(g_left, blur=15, offset_y=4, color=QColor(0,0,0,10))
        gl_lay = QVBoxLayout(g_left)
        gl_lay.setContentsMargins(24,24,24,24)
        gl_lbl = QLabel("Rental Trends – Last 30 Days")
        gl_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; margin-bottom: 12px; font-family: 'Inter', sans-serif;")
        gl_lay.addWidget(gl_lbl)
        
        self.fig_line = Figure(facecolor='white', figsize=(6, 3))
        self.fig_line.subplots_adjust(left=0.08, right=0.95, top=0.9, bottom=0.15)
        self.can_line = FigureCanvas(self.fig_line)
        self.ax_line = self.fig_line.add_subplot(111)
        self.ax_line.plot([1,5,10,15,20,25,30], [10,25,18,30,45,35,50], color='#4F46E5', marker='o', lw=2.5, markersize=6)
        self.ax_line.spines['top'].set_visible(False)
        self.ax_line.spines['right'].set_visible(False)
        self.ax_line.spines['left'].set_color('#E5E7EB')
        self.ax_line.spines['bottom'].set_color('#E5E7EB')
        self.ax_line.tick_params(axis='x', colors='#6B7280')
        self.ax_line.tick_params(axis='y', colors='#6B7280')
        self.can_line.draw()
        gl_lay.addWidget(self.can_line)
        row2.addWidget(g_left, 2)
        
        # Right Graph (Bar Chart - 1/3 width)
        g_right = QFrame()
        g_right.setObjectName("card")
        g_right.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(g_right, blur=15, offset_y=4, color=QColor(0,0,0,10))
        gr_lay = QVBoxLayout(g_right)
        gr_lay.setContentsMargins(24,24,24,24)
        gr_lbl = QLabel("Top Performing Vehicle Classes")
        gr_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; margin-bottom: 12px; font-family: 'Inter', sans-serif;")
        gr_lay.addWidget(gr_lbl)
        
        self.fig_bar = Figure(facecolor='white', figsize=(3, 3))
        self.fig_bar.subplots_adjust(left=0.15, right=0.95, top=0.9, bottom=0.15)
        self.can_bar = FigureCanvas(self.fig_bar)
        self.ax_bar = self.fig_bar.add_subplot(111)
        self.ax_bar.bar(['SUV', 'Sedan', 'Luxury'], [45, 60, 20], color=['#10B981', '#F59E0B', '#4F46E5'], width=0.6, align='center')
        self.ax_bar.spines['top'].set_visible(False)
        self.ax_bar.spines['right'].set_visible(False)
        self.ax_bar.spines['left'].set_color('#E5E7EB')
        self.ax_bar.spines['bottom'].set_color('#E5E7EB')
        self.ax_bar.tick_params(axis='x', colors='#6B7280')
        self.ax_bar.tick_params(axis='y', colors='#6B7280')
        self.can_bar.draw()
        gr_lay.addWidget(self.can_bar)
        row2.addWidget(g_right, 1)
        
        vbox.addLayout(row2)
        
        # --- QUICK ACTIONS, ACTIVITY FEED, CALENDAR ---
        row3 = QHBoxLayout()
        row3.setSpacing(24)
        
        # Quick Actions
        qa_frame = QFrame()
        qa_frame.setObjectName("card")
        qa_frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(qa_frame, blur=15, offset_y=4, color=QColor(0,0,0,10))
        qa_lay = QVBoxLayout(qa_frame)
        qa_lay.setContentsMargins(24,24,24,24)
        qa_lay.setSpacing(16)
        qa_lbl = QLabel("Quick Actions")
        qa_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; font-family: 'Inter', sans-serif;")
        qa_lay.addWidget(qa_lbl)
        
        b1 = QPushButton("  Book New Rental")
        b1.setStyleSheet(style_manager.BTN_PRIMARY)
        b1.setIcon(QIcon.fromTheme("list-add"))
        b2 = QPushButton("  Add Vehicle")
        b2.setStyleSheet(style_manager.BTN_SECONDARY)
        b3 = QPushButton("  Create Invoice")
        b3.setStyleSheet(style_manager.BTN_SECONDARY)
        for b in [b1, b2, b3]:
            qa_lay.addWidget(b)
        qa_lay.addStretch()
        row3.addWidget(qa_frame, 1)
        
        # Activity Feed
        af_frame = QFrame()
        af_frame.setObjectName("card")
        af_frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(af_frame, blur=15, offset_y=4, color=QColor(0,0,0,10))
        af_lay = QVBoxLayout(af_frame)
        af_lay.setContentsMargins(24,24,24,24)
        af_lay.setSpacing(16)
        af_lbl = QLabel("Activity Feed")
        af_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; font-family: 'Inter', sans-serif;")
        af_lay.addWidget(af_lbl)
        
        feeds = [
            ("📄", "Rental created - Booking #1042", "2 mins ago"),
            ("💰", "Payment received - $450.00", "15 mins ago"),
            ("🔧", "Maintenance update - TC-992", "1 hour ago")
        ]
        for icon, txt, time in feeds:
            hl = QHBoxLayout()
            hl.setSpacing(12)
            il = QLabel(icon)
            il.setStyleSheet("font-size: 18px; background: #F3F4F6; border-radius: 8px; padding: 6px;")
            tl = QLabel(txt)
            tl.setStyleSheet("color: #374151; font-weight: 500; font-size: 13px;")
            tml = QLabel(time)
            tml.setStyleSheet("color: #9CA3AF; font-size: 11px;")
            hl.addWidget(il)
            hl.addWidget(tl)
            hl.addStretch()
            hl.addWidget(tml)
            af_lay.addLayout(hl)
        af_lay.addStretch()
        row3.addWidget(af_frame, 1)
        
        # Calendar Grid
        cal_frame = QFrame()
        cal_frame.setObjectName("card")
        cal_frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(cal_frame, blur=15, offset_y=4, color=QColor(0,0,0,10))
        cal_lay = QVBoxLayout(cal_frame)
        cal_lay.setContentsMargins(24,24,24,24)
        cal_lay.setSpacing(16)
        cal_lbl = QLabel("Weekly Availability")
        cal_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; font-family: 'Inter', sans-serif;")
        cal_lay.addWidget(cal_lbl)
        
        grid = QGridLayout()
        grid.setSpacing(6)
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, d in enumerate(days):
            dl = QLabel(d)
            dl.setStyleSheet("color: #6B7280; font-size: 11px; font-weight: 600;")
            dl.setAlignment(Qt.AlignCenter)
            grid.addWidget(dl, 0, i)
        
        for r in range(1, 4):
            for c in range(7):
                bw = QFrame()
                bw.setFixedHeight(18)
                bw.setStyleSheet("background-color: #10B981; border-radius: 4px;" if random.choice([True, False, True]) else "background-color: #E5E7EB; border-radius: 4px;")
                grid.addWidget(bw, r, c)
        
        cal_lay.addLayout(grid)
        cal_lay.addStretch()
        row3.addWidget(cal_frame, 1)
        
        vbox.addLayout(row3)
        
        # --- LOWER TABLES ---
        row4 = QHBoxLayout()
        row4.setSpacing(24)
        
        # Upcoming Maintenance Table
        t1_frame = QFrame()
        t1_frame.setObjectName("card")
        t1_frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(t1_frame, blur=15, offset_y=4, color=QColor(0,0,0,10))
        t1_lay = QVBoxLayout(t1_frame)
        t1_lay.setContentsMargins(24,24,24,24)
        t1_lbl = QLabel("Upcoming Maintenance")
        t1_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; margin-bottom: 12px; font-family: 'Inter', sans-serif;")
        t1_lay.addWidget(t1_lbl)
        
        tab1 = QTableWidget(3, 3)
        tab1.setHorizontalHeaderLabels(["Vehicle", "Service Required", "Due Date"])
        tab1.setStyleSheet(style_manager.TABLE_STYLE)
        tab1.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tab1.setFrameShape(QFrame.NoFrame)
        tab1.setShowGrid(False)
        tab1.setSelectionBehavior(QTableWidget.SelectRows)
        tab1.verticalHeader().setVisible(False)
        tab1.setItem(0, 0, QTableWidgetItem("Toyota Corolla (ABC-123)"))
        tab1.setItem(0, 1, QTableWidgetItem("Oil Change"))
        tab1.setItem(0, 2, QTableWidgetItem("Tomorrow"))
        tab1.setItem(1, 0, QTableWidgetItem("Honda Civic (XYZ-987)"))
        tab1.setItem(1, 1, QTableWidgetItem("Brake Inspection"))
        tab1.setItem(1, 2, QTableWidgetItem("Oct 12, 2026"))
        tab1.setItem(2, 0, QTableWidgetItem("Hyundai Tucson (DEF-456)"))
        tab1.setItem(2, 1, QTableWidgetItem("Tire Rotation"))
        tab1.setItem(2, 2, QTableWidgetItem("Oct 15, 2026"))
        tab1.setFixedHeight(160)
        t1_lay.addWidget(tab1)
        row4.addWidget(t1_frame)
        
        # Pending Agreements Table
        t2_frame = QFrame()
        t2_frame.setObjectName("card")
        t2_frame.setStyleSheet(style_manager.CARD_STYLE)
        style_manager.apply_shadow(t2_frame, blur=15, offset_y=4, color=QColor(0,0,0,10))
        t2_lay = QVBoxLayout(t2_frame)
        t2_lay.setContentsMargins(24,24,24,24)
        t2_lbl = QLabel("Pending Agreements")
        t2_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #111827; margin-bottom: 12px; font-family: 'Inter', sans-serif;")
        t2_lay.addWidget(t2_lbl)
        
        tab2 = QTableWidget(3, 3)
        tab2.setHorizontalHeaderLabels(["Customer", "Vehicle", "Status"])
        tab2.setStyleSheet(style_manager.TABLE_STYLE)
        tab2.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tab2.setFrameShape(QFrame.NoFrame)
        tab2.setShowGrid(False)
        tab2.setSelectionBehavior(QTableWidget.SelectRows)
        tab2.verticalHeader().setVisible(False)
        tab2.setItem(0, 0, QTableWidgetItem("John Doe"))
        tab2.setItem(0, 1, QTableWidgetItem("Honda Civic (XYZ-987)"))
        tab2.setItem(0, 2, QTableWidgetItem("Awaiting Signature"))
        tab2.setItem(1, 0, QTableWidgetItem("Sarah Smith"))
        tab2.setItem(1, 1, QTableWidgetItem("Ford Ranger (LMN-234)"))
        tab2.setItem(1, 2, QTableWidgetItem("Review Pending"))
        tab2.setItem(2, 0, QTableWidgetItem("Ali Ahmed"))
        tab2.setItem(2, 1, QTableWidgetItem("Suzuki Alto (QWE-876)"))
        tab2.setItem(2, 2, QTableWidgetItem("Awaiting Signature"))
        tab2.setFixedHeight(160)
        t2_lay.addWidget(tab2)
        row4.addWidget(t2_frame)
        
        vbox.addLayout(row4)
        
        scroll.setWidget(cont)
        layout.addWidget(scroll)

    def refresh_stats(self): pass