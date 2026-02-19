from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from db.conexion import get_connection
from datetime import datetime
from ui.pagos import PagosWindow


class MembresiasWindow(QWidget):
    def __init__(self):
        super().__init__()

        layout_principal = QVBoxLayout()

        titulo = QLabel("💳 Membresías Activas")
        titulo.setObjectName("titulo")

        layout_buscar = QHBoxLayout()

        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar cliente por nombre...")
        self.txt_buscar.textChanged.connect(self.cargar_membresias)

        layout_buscar.addWidget(self.txt_buscar)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(8)
        self.tabla.setHorizontalHeaderLabels([
            "ID", "Cliente", "Tipo", "Monto",
            "Inicio", "Fin", "Estado", "Acción"
        ])

        self.tabla.setColumnWidth(0, 60)
        self.tabla.setColumnWidth(1, 240)
        self.tabla.setColumnWidth(2, 150)
        self.tabla.setColumnWidth(3, 90)
        self.tabla.setColumnWidth(4, 110)
        self.tabla.setColumnWidth(5, 110)
        self.tabla.setColumnWidth(6, 100)
        self.tabla.setColumnWidth(7, 110)

        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout_principal.addWidget(titulo)
        layout_principal.addLayout(layout_buscar)
        layout_principal.addWidget(self.tabla)

        self.setLayout(layout_principal)

        self.cargar_membresias()

    # --------------------------------------------------
    # 🔥 CARGAR MEMBRESÍAS (UNA POR CLIENTE)
    # --------------------------------------------------
    def cargar_membresias(self):
        filtro = self.txt_buscar.text().strip().lower()

        conn = get_connection()
        cursor = conn.cursor()

        # 🔥 SOLO UNA MEMBRESÍA POR CLIENTE (LA MÁS RECIENTE)
        if filtro:
            cursor.execute("""
                SELECT m.id,
                       m.cliente_id,
                       c.nombre || ' ' || c.apellido,
                       m.tipo,
                       m.monto,
                       m.fecha_inicio,
                       m.fecha_fin,
                       m.estado
                FROM membresias m
                INNER JOIN clientes c ON m.cliente_id = c.id
                WHERE m.id IN (
                    SELECT MAX(id)
                    FROM membresias
                    GROUP BY cliente_id
                )
                AND (LOWER(c.nombre) LIKE ? OR LOWER(c.apellido) LIKE ?)
                ORDER BY m.id DESC
            """, (f"%{filtro}%", f"%{filtro}%"))
        else:
            cursor.execute("""
                SELECT m.id,
                       m.cliente_id,
                       c.nombre || ' ' || c.apellido,
                       m.tipo,
                       m.monto,
                       m.fecha_inicio,
                       m.fecha_fin,
                       m.estado
                FROM membresias m
                INNER JOIN clientes c ON m.cliente_id = c.id
                WHERE m.id IN (
                    SELECT MAX(id)
                    FROM membresias
                    GROUP BY cliente_id
                )
                ORDER BY m.id DESC
            """)

        datos = cursor.fetchall()

        hoy = datetime.now().date()

        self.tabla.setRowCount(0)

        for fila_num, fila_data in enumerate(datos):
            id_m = fila_data[0]
            cliente_id = fila_data[1]
            cliente = fila_data[2]
            tipo = fila_data[3]
            monto = fila_data[4]
            inicio = fila_data[5]
            fin = fila_data[6]
            estado = fila_data[7]

            # 🔥 Verificar vencimiento real y actualizar BD
            try:
                fin_date = datetime.strptime(fin, "%Y-%m-%d").date()

                if fin_date < hoy and estado != "VENCIDA":
                    estado = "VENCIDA"
                    cursor.execute(
                        "UPDATE membresias SET estado='VENCIDA' WHERE id=?",
                        (id_m,)
                    )
                    conn.commit()

            except:
                pass

            self.tabla.insertRow(fila_num)

            valores = [id_m, cliente, tipo, monto, inicio, fin, estado]

            for col_num, valor in enumerate(valores):
                item = QTableWidgetItem(str(valor))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)

                # 🎨 Colores
                if col_num == 6:
                    if estado == "ACTIVA":
                        item.setForeground(Qt.GlobalColor.darkGreen)
                    elif estado == "VENCIDA":
                        item.setForeground(Qt.GlobalColor.red)
                    else:
                        item.setForeground(Qt.GlobalColor.darkYellow)

                self.tabla.setItem(fila_num, col_num, item)

            # 🔥 BOTÓN RENOVAR
            btn_renovar = QPushButton("🔄 Renovar")
            btn_renovar.setStyleSheet("""
                QPushButton {
                    background-color: #f39c12;
                    color: white;
                    border-radius: 6px;
                    padding: 4px;
                }
                QPushButton:hover {
                    background-color: #e67e22;
                }
            """)
            btn_renovar.clicked.connect(
                lambda _, id_m=id_m: self.abrir_ventana_pago(id_m)
            )
            self.tabla.setCellWidget(fila_num, 7, btn_renovar)

        conn.close()

    # --------------------------------------------------
    # 🔥 ABRIR VENTANA DE RENOVACIÓN
    # --------------------------------------------------
    def abrir_ventana_pago(self, id_membresia):

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cliente_id, tipo, monto
            FROM membresias
            WHERE id = ?
        """, (id_membresia,))

        datos = cursor.fetchone()
        conn.close()

        if not datos:
            QMessageBox.warning(self, "Error", "No se encontró la membresía")
            return

        cliente_id, tipo, monto = datos

        pagos = PagosWindow()

        ventana = pagos.registrar_pago(
            cliente_id=cliente_id,
            tipo_preseleccionado=tipo,
            monto_predefinido=monto
        )

        if ventana:
            ventana.closeEvent = lambda event: self.cargar_membresias()
