from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget
)
from PyQt6.QtCore import Qt

from ui.reportes import ReportesWindow
from ui.clientes import ClientesWindow
from ui.membresias import MembresiasWindow
from ui.pagos import PagosWindow
from ui.asistencias import AsistenciasWindow


class DashboardWindow(QWidget):
    def __init__(self, usuario, rol):
        super().__init__()
        self.usuario = usuario
        self.rol = rol

        self.setWindowTitle("WILD DOG GYM - Dashboard")
        self.setMinimumSize(1200, 700)

        layout_principal = QHBoxLayout()
        layout_principal.setContentsMargins(10, 10, 10, 10)
        layout_principal.setSpacing(12)

        # ==========================
        # SIDEBAR
        # ==========================
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #0f172a;
                border: none;
            }
        """)

        layout_sidebar = QVBoxLayout()
        layout_sidebar.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout_sidebar.setContentsMargins(15, 20, 15, 20)
        layout_sidebar.setSpacing(12)

        lbl_logo = QLabel("🐺 WILD DOG GYM")
        lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_logo.setStyleSheet("""
            color: white;
            font-size: 18px;
            font-weight: bold;
            background: transparent;
            border: none;
        """)

        # Card usuario
        user_card = QFrame()
        user_card.setStyleSheet("""
            QFrame {
                background-color: #1e293b;
                border-radius: 12px;
                padding: 12px;
                border: none;
            }
        """)

        layout_user_card = QVBoxLayout()
        layout_user_card.setContentsMargins(12, 12, 12, 12)
        layout_user_card.setSpacing(5)

        lbl_user = QLabel(f"👤 {usuario}")
        lbl_user.setStyleSheet("color: white; font-weight: bold;")
        lbl_user.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_rol = QLabel(f"🔑 {rol.upper()}")
        lbl_rol.setStyleSheet("color: #cbd5e1; font-size: 12px;")
        lbl_rol.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout_user_card.addWidget(lbl_user)
        layout_user_card.addWidget(lbl_rol)
        user_card.setLayout(layout_user_card)

        # ==========================
        # BOTONES MENÚ (ORDEN CORRECTO)
        # ==========================

        btn_clientes = QPushButton("👤  Clientes")
        btn_clientes.setStyleSheet(self.estilo_boton())
        btn_clientes.clicked.connect(lambda: self.paginas.setCurrentIndex(1))

        btn_pagos = QPushButton("💰  Pagos")
        btn_pagos.setStyleSheet(self.estilo_boton())
        btn_pagos.clicked.connect(lambda: self.paginas.setCurrentIndex(3))

        btn_membresias = QPushButton("💳  Membresías")
        btn_membresias.setStyleSheet(self.estilo_boton())
        btn_membresias.clicked.connect(lambda: self.paginas.setCurrentIndex(2))

        btn_asistencias = QPushButton("🕒  Asistencias")
        btn_asistencias.setStyleSheet(self.estilo_boton())
        btn_asistencias.clicked.connect(lambda: self.paginas.setCurrentIndex(4))

        btn_reportes = QPushButton("📊  Reportes")
        btn_reportes.setStyleSheet(self.estilo_boton())
        btn_reportes.clicked.connect(self.abrir_reportes)

        btn_salir = QPushButton("🚪  Salir")
        btn_salir.setStyleSheet(self.estilo_boton())
        btn_salir.clicked.connect(self.close)

        layout_sidebar.addWidget(lbl_logo)
        layout_sidebar.addSpacing(10)
        layout_sidebar.addWidget(user_card)
        layout_sidebar.addSpacing(20)

        layout_sidebar.addWidget(btn_clientes)
        layout_sidebar.addWidget(btn_pagos)
        layout_sidebar.addWidget(btn_membresias)
        layout_sidebar.addWidget(btn_asistencias)
        layout_sidebar.addWidget(btn_reportes)

        layout_sidebar.addStretch()
        layout_sidebar.addWidget(btn_salir)

        sidebar.setLayout(layout_sidebar)

        # ==========================
        # CONTENIDO PRINCIPAL
        # ==========================
        contenedor = QFrame()
        contenedor.setObjectName("contenedorPrincipal")
        contenedor.setStyleSheet("""
            QFrame#contenedorPrincipal {
                background-color: #f4f6fb;
                border-radius: 15px;
            }
        """)

        layout_contenedor = QVBoxLayout()
        layout_contenedor.setContentsMargins(15, 15, 15, 15)
        layout_contenedor.setSpacing(10)

        # 🔥 HEADER (se controla dinámicamente)
        self.header = QFrame()
        self.header.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 14px;
                border: 1px solid #e5e7eb;
            }
        """)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(15, 12, 15, 12)

        self.lbl_titulo = QLabel("📌 Panel Principal")
        self.lbl_titulo.setStyleSheet("font-size: 18px; font-weight: bold; color: #111827;")

        self.lbl_sub = QLabel("Sistema Gym WILD DOG")
        self.lbl_sub.setStyleSheet("font-size: 13px; color: #6b7280;")

        header_info = QVBoxLayout()
        header_info.setSpacing(2)
        header_info.addWidget(self.lbl_titulo)
        header_info.addWidget(self.lbl_sub)

        header_layout.addLayout(header_info)
        header_layout.addStretch()

        self.header.setLayout(header_layout)

        # ==========================
        # PÁGINAS
        # ==========================
        self.paginas = QStackedWidget()

        self.reportes_window = ReportesWindow()
        self.clientes_window = ClientesWindow()
        self.membresias_window = MembresiasWindow()
        self.pagos_window = PagosWindow()
        self.asistencias_window = AsistenciasWindow()

        self.paginas.addWidget(self.reportes_window)     # 0
        self.paginas.addWidget(self.clientes_window)     # 1
        self.paginas.addWidget(self.membresias_window)   # 2
        self.paginas.addWidget(self.pagos_window)        # 3
        self.paginas.addWidget(self.asistencias_window)  # 4

        layout_contenedor.addWidget(self.header)
        layout_contenedor.addWidget(self.paginas)

        contenedor.setLayout(layout_contenedor)

        layout_principal.addWidget(sidebar)
        layout_principal.addWidget(contenedor)

        self.setLayout(layout_principal)

        # 🔥 Detectar cambio de página
        self.paginas.currentChanged.connect(self.actualizar_header)
        self.actualizar_header(0)

    # ==========================
    # ESTILO BOTONES
    # ==========================
    def estilo_boton(self):
        return """
            QPushButton {
                background-color: transparent;
                color: white;
                padding: 10px;
                text-align: left;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1e293b;
            }
        """

    # ==========================
    # HEADER DINÁMICO
    # ==========================
    def actualizar_header(self, index):

        if index == 0:
            # 🔥 Panel Principal sin bordes
            self.header.setStyleSheet("""
                QFrame {
                    background-color: transparent;
                    border: none;
                }
            """)
            self.lbl_titulo.setText("📌 Panel Principal")
            self.lbl_sub.setText("Sistema Gym WILD DOG")

        else:
            # 🔥 Restaurar diseño para otros módulos
            self.header.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border-radius: 14px;
                    border: 1px solid #e5e7eb;
                }
            """)

    # ==========================
    # REPORTES
    # ==========================
    def abrir_reportes(self):
        self.reportes_window.cargar_datos()
        self.paginas.setCurrentIndex(0)
