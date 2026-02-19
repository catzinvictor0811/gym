from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QMessageBox
)
from PyQt6.QtCore import Qt
from datetime import datetime
from db.conexion import get_connection


class AsistenciasWindow(QWidget):
    def __init__(self):
        super().__init__()

        layout_principal = QVBoxLayout()

        titulo = QLabel("🕒 Control de Asistencias")
        titulo.setObjectName("titulo")

        # Buscador
        layout_buscar = QHBoxLayout()

        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar cliente por nombre o apellido...")
        self.txt_buscar.textChanged.connect(self.cargar_clientes)

        layout_buscar.addWidget(self.txt_buscar)

        # Tabla clientes
        self.tabla_clientes = QTableWidget()
        self.tabla_clientes.setColumnCount(5)
        self.tabla_clientes.setHorizontalHeaderLabels([
            "ID", "Nombre", "Teléfono", "Membresía", "Vence"
        ])

        self.tabla_clientes.setColumnWidth(0, 60)
        self.tabla_clientes.setColumnWidth(1, 250)
        self.tabla_clientes.setColumnWidth(2, 150)
        self.tabla_clientes.setColumnWidth(3, 160)
        self.tabla_clientes.setColumnWidth(4, 120)

        self.tabla_clientes.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Botones
        layout_botones = QHBoxLayout()

        self.btn_registrar = QPushButton("✅ Registrar Entrada")
        self.btn_registrar.setObjectName("success")
        self.btn_registrar.clicked.connect(self.registrar_entrada)

        btn_historial = QPushButton("📋 Ver Historial")
        btn_historial.clicked.connect(self.ver_historial)

        layout_botones.addWidget(self.btn_registrar)
        layout_botones.addWidget(btn_historial)

        layout_principal.addWidget(titulo)
        layout_principal.addLayout(layout_buscar)
        layout_principal.addWidget(self.tabla_clientes)
        layout_principal.addLayout(layout_botones)

        self.setLayout(layout_principal)

        self.cargar_clientes()

    # -----------------------------
    # CARGAR CLIENTES + MEMBRESÍA
    # -----------------------------
    def cargar_clientes(self):
        filtro = self.txt_buscar.text().strip().lower()

        conn = get_connection()
        cursor = conn.cursor()

        if filtro:
            cursor.execute("""
                SELECT c.id,
                       c.nombre || ' ' || c.apellido,
                       c.telefono,
                       IFNULL(m.tipo, 'SIN MEMBRESÍA'),
                       IFNULL(m.fecha_fin, '---')
                FROM clientes c
                LEFT JOIN membresias m ON c.id = m.cliente_id
                WHERE (LOWER(c.nombre) LIKE ? OR LOWER(c.apellido) LIKE ?)
                AND (m.estado='ACTIVA' OR m.estado IS NULL)
                ORDER BY c.nombre ASC
            """, (f"%{filtro}%", f"%{filtro}%"))
        else:
            cursor.execute("""
                SELECT c.id,
                       c.nombre || ' ' || c.apellido,
                       c.telefono,
                       IFNULL(m.tipo, 'SIN MEMBRESÍA'),
                       IFNULL(m.fecha_fin, '---')
                FROM clientes c
                LEFT JOIN membresias m ON c.id = m.cliente_id
                WHERE (m.estado='ACTIVA' OR m.estado IS NULL)
                ORDER BY c.nombre ASC
            """)

        datos = cursor.fetchall()
        conn.close()

        self.tabla_clientes.setRowCount(0)

        hoy = datetime.now().date()

        for fila_num, fila_data in enumerate(datos):
            self.tabla_clientes.insertRow(fila_num)

            cliente_id = fila_data[0]
            nombre = fila_data[1]
            telefono = fila_data[2]
            tipo = fila_data[3]
            vence = fila_data[4]

            estado = "ACTIVA"

            # Validar vencimiento
            if vence != "---":
                try:
                    fin_date = datetime.strptime(vence, "%Y-%m-%d").date()
                    if fin_date < hoy:
                        estado = "VENCIDA"
                except:
                    pass
            else:
                estado = "SIN MEMBRESÍA"

            valores = [cliente_id, nombre, telefono, tipo, vence]

            for col_num, valor in enumerate(valores):
                item = QTableWidgetItem(str(valor))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)

                # colorear vencimiento
                if col_num == 4:
                    if estado == "VENCIDA":
                        item.setForeground(Qt.GlobalColor.red)
                    elif estado == "ACTIVA":
                        item.setForeground(Qt.GlobalColor.darkGreen)

                self.tabla_clientes.setItem(fila_num, col_num, item)

    # -----------------------------
    # REGISTRAR ENTRADA
    # -----------------------------
    def registrar_entrada(self):
        fila = self.tabla_clientes.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un cliente.")
            return

        cliente_id = self.tabla_clientes.item(fila, 0).text()
        cliente_nombre = self.tabla_clientes.item(fila, 1).text()
        vence = self.tabla_clientes.item(fila, 4).text()

        hoy = datetime.now().date()

        if vence == "---":
            QMessageBox.critical(self, "Acceso Denegado", "Este cliente NO tiene membresía.")
            return

        try:
            fin_date = datetime.strptime(vence, "%Y-%m-%d").date()
            if fin_date < hoy:
                QMessageBox.critical(self, "Acceso Denegado", "La membresía está VENCIDA.")
                return
        except:
            QMessageBox.critical(self, "Error", "Fecha inválida en membresía.")
            return

        fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO asistencias (cliente_id, fecha_hora)
            VALUES (?, ?)
        """, (cliente_id, fecha_hora))

        conn.commit()
        conn.close()

        QMessageBox.information(self, "Entrada Registrada", f"Entrada registrada para {cliente_nombre}.")

    # -----------------------------
    # VER HISTORIAL
    # -----------------------------
    def ver_historial(self):
        fila = self.tabla_clientes.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un cliente.")
            return

        cliente_id = self.tabla_clientes.item(fila, 0).text()
        cliente_nombre = self.tabla_clientes.item(fila, 1).text()

        ventana = QWidget()
        ventana.setWindowTitle(f"Historial - {cliente_nombre}")
        ventana.setFixedSize(600, 400)

        layout = QVBoxLayout()

        lbl = QLabel(f"📋 Historial de asistencias de: {cliente_nombre}")
        lbl.setObjectName("titulo")

        tabla = QTableWidget()
        tabla.setColumnCount(2)
        tabla.setHorizontalHeaderLabels(["ID", "Fecha y Hora"])
        tabla.setColumnWidth(0, 80)
        tabla.setColumnWidth(1, 450)
        tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, fecha_hora
            FROM asistencias
            WHERE cliente_id=?
            ORDER BY id DESC
        """, (cliente_id,))

        datos = cursor.fetchall()
        conn.close()

        tabla.setRowCount(0)

        for fila_num, fila_data in enumerate(datos):
            tabla.insertRow(fila_num)
            tabla.setItem(fila_num, 0, QTableWidgetItem(str(fila_data[0])))
            tabla.setItem(fila_num, 1, QTableWidgetItem(str(fila_data[1])))

        layout.addWidget(lbl)
        layout.addWidget(tabla)

        ventana.setLayout(layout)
        ventana.show()

        self.ventana_historial = ventana
