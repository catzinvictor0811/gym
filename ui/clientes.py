from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QMessageBox
)
from PyQt6.QtCore import Qt
from datetime import datetime
from db.conexion import get_connection


class ClientesWindow(QWidget):
    def __init__(self):
        super().__init__()

        layout_principal = QVBoxLayout()

        titulo = QLabel("👤 Gestión de Clientes")
        titulo.setObjectName("titulo")

        # Buscador
        layout_buscar = QHBoxLayout()

        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar cliente por nombre...")
        self.txt_buscar.textChanged.connect(self.cargar_clientes)

        btn_nuevo = QPushButton("➕ Nuevo Cliente")
        btn_nuevo.setObjectName("success")
        btn_nuevo.clicked.connect(self.agregar_cliente)

        layout_buscar.addWidget(self.txt_buscar)
        layout_buscar.addWidget(btn_nuevo)

        # Tabla
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido", "Teléfono", "Correo", "Registro"])
        self.tabla.setColumnWidth(0, 60)
        self.tabla.setColumnWidth(1, 160)
        self.tabla.setColumnWidth(2, 160)
        self.tabla.setColumnWidth(3, 140)
        self.tabla.setColumnWidth(4, 220)
        self.tabla.setColumnWidth(5, 120)

        # Botones inferiores
        layout_botones = QHBoxLayout()

        btn_editar = QPushButton("✏️ Editar")
        btn_editar.clicked.connect(self.editar_cliente)

        btn_eliminar = QPushButton("🗑 Eliminar")
        btn_eliminar.setObjectName("danger")
        btn_eliminar.clicked.connect(self.eliminar_cliente)

        layout_botones.addWidget(btn_editar)
        layout_botones.addWidget(btn_eliminar)

        layout_principal.addWidget(titulo)
        layout_principal.addLayout(layout_buscar)
        layout_principal.addWidget(self.tabla)
        layout_principal.addLayout(layout_botones)

        self.setLayout(layout_principal)
        self.cargar_clientes()

    def cargar_clientes(self):
        filtro = self.txt_buscar.text().strip().lower()

        conn = get_connection()
        cursor = conn.cursor()

        if filtro:
            cursor.execute("""
                SELECT id, nombre, apellido, telefono, correo, fecha_registro
                FROM clientes
                WHERE LOWER(nombre) LIKE ?
                ORDER BY id DESC
            """, (f"%{filtro}%",))
        else:
            cursor.execute("""
                SELECT id, nombre, apellido, telefono, correo, fecha_registro
                FROM clientes
                ORDER BY id DESC
            """)

        datos = cursor.fetchall()
        conn.close()

        self.tabla.setRowCount(0)

        for fila_num, fila_data in enumerate(datos):
            self.tabla.insertRow(fila_num)
            for col_num, valor in enumerate(fila_data):
                item = QTableWidgetItem(str(valor))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.tabla.setItem(fila_num, col_num, item)

    def agregar_cliente(self):
        nombre, ok1 = self.input_dialog("Nuevo Cliente", "Nombre:")
        if not ok1 or nombre.strip() == "":
            return

        apellido, ok2 = self.input_dialog("Nuevo Cliente", "Apellido:")
        if not ok2 or apellido.strip() == "":
            return

        telefono, ok3 = self.input_dialog("Nuevo Cliente", "Teléfono:")
        if not ok3:
            telefono = ""

        correo, ok4 = self.input_dialog("Nuevo Cliente", "Correo:")
        if not ok4:
            correo = ""

        fecha_registro = datetime.now().strftime("%Y-%m-%d")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO clientes (nombre, apellido, telefono, correo, fecha_registro)
            VALUES (?, ?, ?, ?, ?)
        """, (nombre, apellido, telefono, correo, fecha_registro))

        conn.commit()
        conn.close()

        QMessageBox.information(self, "Correcto", "Cliente registrado correctamente.")
        self.cargar_clientes()

    def editar_cliente(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un cliente.")
            return

        cliente_id = self.tabla.item(fila, 0).text()

        nombre_actual = self.tabla.item(fila, 1).text()
        apellido_actual = self.tabla.item(fila, 2).text()
        telefono_actual = self.tabla.item(fila, 3).text()
        correo_actual = self.tabla.item(fila, 4).text()

        nombre, ok1 = self.input_dialog("Editar Cliente", "Nombre:", nombre_actual)
        if not ok1 or nombre.strip() == "":
            return

        apellido, ok2 = self.input_dialog("Editar Cliente", "Apellido:", apellido_actual)
        if not ok2 or apellido.strip() == "":
            return

        telefono, ok3 = self.input_dialog("Editar Cliente", "Teléfono:", telefono_actual)
        if not ok3:
            telefono = telefono_actual

        correo, ok4 = self.input_dialog("Editar Cliente", "Correo:", correo_actual)
        if not ok4:
            correo = correo_actual

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE clientes
            SET nombre=?, apellido=?, telefono=?, correo=?
            WHERE id=?
        """, (nombre, apellido, telefono, correo, cliente_id))

        conn.commit()
        conn.close()

        QMessageBox.information(self, "Actualizado", "Cliente actualizado correctamente.")
        self.cargar_clientes()

    def eliminar_cliente(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un cliente.")
            return

        cliente_id = self.tabla.item(fila, 0).text()
        nombre = self.tabla.item(fila, 1).text()

        confirm = QMessageBox.question(
            self,
            "Confirmar",
            f"¿Seguro que deseas eliminar a {nombre}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM clientes WHERE id=?", (cliente_id,))
            conn.commit()
            conn.close()

            QMessageBox.information(self, "Eliminado", "Cliente eliminado correctamente.")
            self.cargar_clientes()

    def input_dialog(self, titulo, texto, valor=""):
        from PyQt6.QtWidgets import QInputDialog
        return QInputDialog.getText(self, titulo, texto, text=valor)
