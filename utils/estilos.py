def estilo_global():
    return """
    QWidget {
        font-family: Arial;
        font-size: 14px;
        background-color: #f4f6fb;
        color: #111827;
    }

    QLabel#titulo {
        font-size: 22px;
        font-weight: bold;
        color: #111827;
    }

    QLabel#subtitulo {
        font-size: 18px;
        font-weight: bold;
        color: #111827;
    }

    QLabel#miniTitulo {
        font-size: 13px;
        font-weight: bold;
        color: #111827;
    }

    QLabel#valorCard {
        font-size: 22px;
        font-weight: bold;
        color: #111827;
    }

    QLabel#valorCardNegro {
        font-size: 22px;
        font-weight: bold;
        color: #111827;
    }

    QPushButton {
        background-color: #2563eb;
        color: white;
        border: none;
        padding: 10px;
        border-radius: 10px;
        font-weight: bold;
    }

    QPushButton:hover {
        background-color: #1d4ed8;
    }

    QPushButton#danger {
        background-color: #ef4444;
    }

    QPushButton#danger:hover {
        background-color: #dc2626;
    }

    QPushButton#success {
        background-color: #22c55e;
    }

    QPushButton#success:hover {
        background-color: #16a34a;
    }

    QLineEdit {
        background-color: white;
        padding: 10px;
        border-radius: 10px;
        border: 1px solid #d1d5db;
        color: #111827;
    }

    QLineEdit:focus {
        border: 2px solid #2563eb;
    }

    QTableWidget {
        background-color: white;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        gridline-color: #e5e7eb;
        selection-background-color: #2563eb;
        selection-color: white;
    }

    QTableWidget::item {
        padding: 8px;
    }

    QHeaderView::section {
        background-color: #3b82f6;
        color: white;
        padding: 10px;
        border: none;
        font-weight: bold;
        font-size: 13px;
    }

    /* Sidebar */
    QFrame#sidebar {
        background-color: #0f172a;
        border-radius: 15px;
    }

    QLabel#userInfo {
        color: white;
        font-weight: bold;
        font-size: 13px;
    }

    QPushButton#menuBtn {
        background-color: transparent;
        color: white;
        text-align: left;
        padding: 12px;
        border-radius: 10px;
        font-weight: normal;
        font-size: 14px;
    }

    QPushButton#menuBtn:hover {
        background-color: #1e293b;
    }

    QPushButton#menuBtn:pressed {
        background-color: #334155;
    }

    /* Cards */
    QFrame#cardAzul {
        background-color: #6366f1;
        border-radius: 14px;
        padding: 10px;
    }

    QFrame#cardVerde {
        background-color: #10b981;
        border-radius: 14px;
        padding: 10px;
    }

    QFrame#cardRojo {
        background-color: #ef4444;
        border-radius: 14px;
        padding: 10px;
    }

    QFrame#cardAmarillo {
        background-color: #f59e0b;
        border-radius: 14px;
        padding: 10px;
    }

    QFrame#cardCeleste {
        background-color: #3b82f6;
        border-radius: 14px;
        padding: 10px;
    }

    QFrame#cardBlanco {
        background-color: white;
        border-radius: 14px;
        padding: 12px;
        border: 1px solid #e5e7eb;
    }

    /* Scrollbar */
    QScrollBar:vertical {
        border: none;
        background: #e5e7eb;
        width: 10px;
        margin: 0px;
        border-radius: 5px;
    }

    QScrollBar::handle:vertical {
        background: #9ca3af;
        min-height: 30px;
        border-radius: 5px;
    }

    QScrollBar::handle:vertical:hover {
        background: #6b7280;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
        background: none;
    }

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
        background: none;
    }
    """
