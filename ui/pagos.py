from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QComboBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt
from datetime import datetime, timedelta
from db.conexion import get_connection


# -----------------------------
# PRECIOS OFICIALES WILD DOG GYM
# -----------------------------
MEMBRESIAS = {
    "Diaria": {"precio": 40, "dias": 1},
    "Semanal": {"precio": 180, "dias": 7},
    "Quincenal": {"precio": 280, "dias": 15},
    "Mensual": {"precio": 500, "dias": 30},
    "Mensual Estudiante": {"precio": 450, "dias": 30},
}


class PagosWindow(QWidget):
    def __init__(self):
        super().__init__()

        layout_principal = QVBoxLayout()

        titulo = QLabel("💰 Pagos y Activación de Membresías")
        titulo.setObjectName("titulo")

        layout_buscar = QHBoxLayout()

        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar cliente por nombre...")
        self.txt_buscar.textChanged.connect(self.cargar_pagos)

        btn_nuevo = QPushButton("➕ Registrar Pago")
        btn_nuevo.setObjectName("success")
        btn_nuevo.clicked.connect(self.registrar_pago)

        layout_buscar.addWidget(self.txt_buscar)
        layout_buscar.addWidget(btn_nuevo)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(9)
        self.tabla.setHorizontalHeaderLabels([
            "ID", "Cliente", "Membresía", "Monto", "Método",
            "Fecha Pago", "Inicio", "Fin", "Descripción"
        ])
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.lbl_total = QLabel("Total mostrado: $0.00")
        self.lbl_total.setStyleSheet("font-size: 15px; font-weight: bold; color: #222;")

        layout_botones = QHBoxLayout()

        btn_eliminar = QPushButton("🗑 Eliminar Pago")
        btn_eliminar.setObjectName("danger")
        btn_eliminar.clicked.connect(self.eliminar_pago)

        layout_botones.addWidget(btn_eliminar)

        layout_principal.addWidget(titulo)
        layout_principal.addLayout(layout_buscar)
        layout_principal.addWidget(self.tabla)
        layout_principal.addWidget(self.lbl_total)
        layout_principal.addLayout(layout_botones)

        self.setLayout(layout_principal)

        self.cargar_pagos()

    # ---------------------------
    # CARGAR PAGOS
    # ---------------------------
    def cargar_pagos(self):
        filtro = self.txt_buscar.text().strip().lower()

        conn = get_connection()
        cursor = conn.cursor()

        if filtro:
            cursor.execute("""
                SELECT p.id,
                       c.nombre || ' ' || c.apellido,
                       p.tipo_membresia,
                       p.monto,
                       p.metodo_pago,
                       p.fecha_pago,
                       p.fecha_inicio,
                       p.fecha_fin,
                       p.descripcion
                FROM pagos p
                INNER JOIN clientes c ON p.cliente_id = c.id
                WHERE LOWER(c.nombre) LIKE ? OR LOWER(c.apellido) LIKE ?
                ORDER BY p.id DESC
            """, (f"%{filtro}%", f"%{filtro}%"))
        else:
            cursor.execute("""
                SELECT p.id,
                       c.nombre || ' ' || c.apellido,
                       p.tipo_membresia,
                       p.monto,
                       p.metodo_pago,
                       p.fecha_pago,
                       p.fecha_inicio,
                       p.fecha_fin,
                       p.descripcion
                FROM pagos p
                INNER JOIN clientes c ON p.cliente_id = c.id
                ORDER BY p.id DESC
            """)

        datos = cursor.fetchall()
        conn.close()

        self.tabla.setRowCount(0)
        total = 0

        for fila_num, fila_data in enumerate(datos):
            self.tabla.insertRow(fila_num)

            for col_num, valor in enumerate(fila_data):
                item = QTableWidgetItem("" if valor is None else str(valor))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.tabla.setItem(fila_num, col_num, item)

            total += float(fila_data[3])

        self.lbl_total.setText(f"Total mostrado: ${total:.2f}")

    # ---------------------------
    # OBTENER CLIENTES
    # ---------------------------
    def obtener_clientes(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, apellido FROM clientes ORDER BY nombre ASC")
        datos = cursor.fetchall()
        conn.close()

        return [{"id": c[0], "nombre": c[1], "apellido": c[2]} for c in datos]

    # ---------------------------
    # REGISTRAR / RENOVAR PAGO
    # ---------------------------
    def registrar_pago(self, cliente_id=None, tipo_preseleccionado=None, monto_predefinido=None):

        clientes = self.obtener_clientes()

        if not clientes:
            QMessageBox.warning(self, "Aviso", "No hay clientes registrados.")
            return None

        ventana = QWidget()
        ventana.setWindowTitle("Registrar Pago y Activar Membresía")
        ventana.setFixedSize(420, 420)

        layout = QVBoxLayout()

        combo_cliente = QComboBox()
        for c in clientes:
            combo_cliente.addItem(f"{c['nombre']} {c['apellido']}", c["id"])

        combo_tipo = QComboBox()
        for tipo in MEMBRESIAS.keys():
            combo_tipo.addItem(tipo)

        spin_monto = QDoubleSpinBox()
        spin_monto.setMaximum(999999)
        spin_monto.setDecimals(2)

        combo_metodo = QComboBox()
        combo_metodo.addItems(["Efectivo", "Transferencia", "Tarjeta"])

        txt_desc = QLineEdit()
        txt_desc.setPlaceholderText("Ej: renovación, promo, etc.")

        btn_guardar = QPushButton("✅ Guardar Pago y Activar")
        btn_guardar.setObjectName("success")

        layout.addWidget(QLabel("Cliente:"))
        layout.addWidget(combo_cliente)
        layout.addWidget(QLabel("Tipo de Membresía:"))
        layout.addWidget(combo_tipo)
        layout.addWidget(QLabel("Monto:"))
        layout.addWidget(spin_monto)
        layout.addWidget(QLabel("Método de pago:"))
        layout.addWidget(combo_metodo)
        layout.addWidget(QLabel("Descripción:"))
        layout.addWidget(txt_desc)
        layout.addSpacing(15)
        layout.addWidget(btn_guardar)

        ventana.setLayout(layout)

        if cliente_id:
            index = combo_cliente.findData(cliente_id)
            combo_cliente.setCurrentIndex(index)

        if tipo_preseleccionado:
            index_tipo = combo_tipo.findText(tipo_preseleccionado)
            combo_tipo.setCurrentIndex(index_tipo)

        if monto_predefinido:
            spin_monto.setValue(float(monto_predefinido))
        else:
            tipo_actual = combo_tipo.currentText()
            spin_monto.setValue(MEMBRESIAS[tipo_actual]["precio"])

        def actualizar_monto():
            tipo = combo_tipo.currentText()
            spin_monto.setValue(MEMBRESIAS[tipo]["precio"])

        combo_tipo.currentIndexChanged.connect(actualizar_monto)

        def guardar():
            cliente_id_sel = combo_cliente.currentData()
            tipo = combo_tipo.currentText()
            monto = spin_monto.value()
            metodo = combo_metodo.currentText()
            descripcion = txt_desc.text().strip()

            fecha_pago = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            fecha_inicio = datetime.now()
            dias = MEMBRESIAS[tipo]["dias"]
            fecha_fin = fecha_inicio + timedelta(days=dias)

            fecha_inicio_str = fecha_inicio.strftime("%Y-%m-%d")
            fecha_fin_str = fecha_fin.strftime("%Y-%m-%d")

            conn = get_connection()
            cursor = conn.cursor()

            # 🔥 Insertar pago
            cursor.execute("""
                INSERT INTO pagos
                (cliente_id, tipo_membresia, monto, metodo_pago,
                 fecha_pago, fecha_inicio, fecha_fin, descripcion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cliente_id_sel, tipo, monto, metodo,
                fecha_pago, fecha_inicio_str, fecha_fin_str, descripcion
            ))

            # 🔥 Verificar si ya existe membresía
            cursor.execute("""
                SELECT id FROM membresias
                WHERE cliente_id = ?
                ORDER BY id DESC
                LIMIT 1
            """, (cliente_id_sel,))

            existente = cursor.fetchone()

            if existente:
                # ACTUALIZAR (NO CREAR NUEVA)
                cursor.execute("""
                    UPDATE membresias
                    SET tipo=?, monto=?, fecha_inicio=?, fecha_fin=?, estado='ACTIVA'
                    WHERE id=?
                """, (
                    tipo, monto,
                    fecha_inicio_str, fecha_fin_str,
                    existente[0]
                ))
            else:
                # CREAR SI NO EXISTE
                cursor.execute("""
                    INSERT INTO membresias
                    (cliente_id, tipo, monto, fecha_inicio, fecha_fin, estado)
                    VALUES (?, ?, ?, ?, ?, 'ACTIVA')
                """, (
                    cliente_id_sel, tipo, monto,
                    fecha_inicio_str, fecha_fin_str
                ))

            conn.commit()
            conn.close()

            QMessageBox.information(ventana, "Correcto", "Pago registrado correctamente.")
            ventana.close()
            self.cargar_pagos()

        btn_guardar.clicked.connect(guardar)

        ventana.setWindowModality(Qt.WindowModality.ApplicationModal)
        ventana.show()

        return ventana

    # ---------------------------
    # ELIMINAR PAGO
    # ---------------------------
    def eliminar_pago(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un pago.")
            return

        pago_id = self.tabla.item(fila, 0).text()

        confirm = QMessageBox.question(
            self,
            "Confirmar",
            "¿Eliminar este pago?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM pagos WHERE id=?", (pago_id,))
            conn.commit()
            conn.close()

            QMessageBox.information(self, "Eliminado", "Pago eliminado correctamente.")
            self.cargar_pagos()
