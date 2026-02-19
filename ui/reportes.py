from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QGridLayout,
    QFrame, QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt
from datetime import datetime

from db.conexion import get_connection


class ReportesWindow(QWidget):
    def __init__(self):
        super().__init__()

        layout_principal = QVBoxLayout()
        layout_principal.setContentsMargins(10, 10, 10, 10)
        layout_principal.setSpacing(15)

        titulo = QLabel("📊 Reportes y Estadísticas")
        titulo.setObjectName("titulo")

        layout_principal.addWidget(titulo)

        # ==========================
        # TARJETAS RESUMEN (IGUAL A IMAGEN)
        # ==========================
        self.grid = QGridLayout()
        self.grid.setSpacing(12)

        self.card_clientes = self.crear_card("👥 Clientes", "0", "cardAzul")
        self.card_membresias_activas = self.crear_card("✅ Membresías Activas", "0", "cardVerde")
        self.card_membresias_vencidas = self.crear_card("❌ Membresías Vencidas", "0", "cardRojo")

        self.card_ingresos_dia = self.crear_card("💰 Ingresos Hoy", "$0", "cardAmarillo")
        self.card_ingresos_mes = self.crear_card("📅 Ingresos Mes", "$0", "cardCeleste")
        self.card_asistencias_hoy = self.crear_card("🕒 Asistencias Hoy", "0", "cardCeleste")

        self.grid.addWidget(self.card_clientes, 0, 0)
        self.grid.addWidget(self.card_membresias_activas, 0, 1)
        self.grid.addWidget(self.card_membresias_vencidas, 0, 2)

        self.grid.addWidget(self.card_ingresos_dia, 1, 0)
        self.grid.addWidget(self.card_ingresos_mes, 1, 1)
        self.grid.addWidget(self.card_asistencias_hoy, 1, 2)

        layout_principal.addLayout(self.grid)

        # ==========================
        # TABLA ÚLTIMOS PAGOS (CON CARD BLANCA)
        # ==========================
        contenedor_tabla = QFrame()
        contenedor_tabla.setObjectName("cardBlanco")

        layout_tabla = QVBoxLayout()
        layout_tabla.setContentsMargins(12, 12, 12, 12)
        layout_tabla.setSpacing(10)

        subtitulo = QLabel("📌 Últimos Pagos Registrados")
        subtitulo.setStyleSheet("font-size: 15px; font-weight: bold; color: #111827;")

        self.tabla_pagos = QTableWidget()
        self.tabla_pagos.setColumnCount(5)
        self.tabla_pagos.setHorizontalHeaderLabels([
            "ID", "Cliente", "Membresía", "Monto", "Fecha"
        ])

        self.tabla_pagos.setColumnWidth(0, 60)
        self.tabla_pagos.setColumnWidth(1, 280)
        self.tabla_pagos.setColumnWidth(2, 150)
        self.tabla_pagos.setColumnWidth(3, 120)
        self.tabla_pagos.setColumnWidth(4, 160)

        self.tabla_pagos.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_pagos.setAlternatingRowColors(True)

        layout_tabla.addWidget(subtitulo)
        layout_tabla.addWidget(self.tabla_pagos)

        contenedor_tabla.setLayout(layout_tabla)

        layout_principal.addWidget(contenedor_tabla)

        self.setLayout(layout_principal)

        self.cargar_datos()

    # -----------------------------
    # CREAR CARD ESTILO MODERNO
    # -----------------------------
    def crear_card(self, titulo, valor, estilo_card):
        card = QFrame()
        card.setObjectName(estilo_card)
        card.setMinimumHeight(85)

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(5)

        lbl_titulo = QLabel(titulo)
        lbl_titulo.setObjectName("miniTitulo")
        lbl_titulo.setAlignment(Qt.AlignmentFlag.AlignLeft)

        lbl_valor = QLabel(valor)
        lbl_valor.setObjectName("valorCard")
        lbl_valor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(lbl_titulo)
        layout.addWidget(lbl_valor)

        card.setLayout(layout)

        card.lbl_valor = lbl_valor
        return card

    # -----------------------------
    # CARGAR DATOS REPORTES
    # -----------------------------
    def cargar_datos(self):
        conn = get_connection()
        cursor = conn.cursor()

        hoy = datetime.now().strftime("%Y-%m-%d")
        mes_actual = datetime.now().strftime("%Y-%m")

        # Clientes
        cursor.execute("SELECT COUNT(*) FROM clientes")
        total_clientes = cursor.fetchone()[0]

        # Membresías activas
        cursor.execute("SELECT COUNT(*) FROM membresias WHERE estado='ACTIVA'")
        activas = cursor.fetchone()[0]

        # Membresías vencidas
        cursor.execute("SELECT COUNT(*) FROM membresias WHERE estado='VENCIDA'")
        vencidas = cursor.fetchone()[0]

        # Ingresos del día
        cursor.execute("""
            SELECT IFNULL(SUM(monto), 0)
            FROM pagos
            WHERE fecha_pago LIKE ?
        """, (f"{hoy}%",))
        ingresos_dia = cursor.fetchone()[0]

        # Ingresos del mes
        cursor.execute("""
            SELECT IFNULL(SUM(monto), 0)
            FROM pagos
            WHERE fecha_pago LIKE ?
        """, (f"{mes_actual}%",))
        ingresos_mes = cursor.fetchone()[0]

        # Asistencias hoy
        cursor.execute("""
            SELECT COUNT(*)
            FROM asistencias
            WHERE fecha_hora LIKE ?
        """, (f"{hoy}%",))
        asistencias_hoy = cursor.fetchone()[0]

        # Últimos pagos
        cursor.execute("""
            SELECT p.id,
                   c.nombre || ' ' || c.apellido,
                   p.tipo_membresia,
                   p.monto,
                   p.fecha_pago
            FROM pagos p
            INNER JOIN clientes c ON c.id = p.cliente_id
            ORDER BY p.id DESC
            LIMIT 10
        """)
        pagos = cursor.fetchall()

        conn.close()

        # actualizar cards
        self.card_clientes.lbl_valor.setText(str(total_clientes))
        self.card_membresias_activas.lbl_valor.setText(str(activas))
        self.card_membresias_vencidas.lbl_valor.setText(str(vencidas))
        self.card_ingresos_dia.lbl_valor.setText(f"${ingresos_dia}")
        self.card_ingresos_mes.lbl_valor.setText(f"${ingresos_mes}")
        self.card_asistencias_hoy.lbl_valor.setText(str(asistencias_hoy))

        # llenar tabla pagos
        self.tabla_pagos.setRowCount(0)

        for fila_num, fila_data in enumerate(pagos):
            self.tabla_pagos.insertRow(fila_num)

            for col_num, valor in enumerate(fila_data):
                self.tabla_pagos.setItem(
                    fila_num,
                    col_num,
                    QTableWidgetItem(str(valor))
                )
