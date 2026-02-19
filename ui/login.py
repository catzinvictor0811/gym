from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from db.conexion import get_connection


class LoginWindow(QWidget):
    def __init__(self, abrir_dashboard_callback):
        super().__init__()
        self.abrir_dashboard_callback = abrir_dashboard_callback
        self.setWindowTitle("WILD DOG GYM - Login")
        self.setFixedSize(400, 450)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        titulo = QLabel("WILD DOG GYM")
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitulo = QLabel("Iniciar sesión")
        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitulo.setStyleSheet("font-size: 16px; color: #444;")

        self.txt_usuario = QLineEdit()
        self.txt_usuario.setPlaceholderText("Usuario")

        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Contraseña")
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)

        btn_login = QPushButton("Entrar")
        btn_login.clicked.connect(self.validar_login)

        layout.addWidget(titulo)
        layout.addSpacing(10)
        layout.addWidget(subtitulo)
        layout.addSpacing(30)
        layout.addWidget(self.txt_usuario)
        layout.addWidget(self.txt_password)
        layout.addSpacing(20)
        layout.addWidget(btn_login)

        self.setLayout(layout)

    def validar_login(self):
        usuario = self.txt_usuario.text().strip()
        password = self.txt_password.text().strip()

        if usuario == "" or password == "":
            QMessageBox.warning(self, "Campos vacíos", "Por favor completa todos los campos.")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT rol FROM usuarios WHERE usuario=? AND password=?", (usuario, password))
        data = cursor.fetchone()

        conn.close()

        if data:
            rol = data[0]
            self.close()
            self.abrir_dashboard_callback(usuario, rol)
        else:
            QMessageBox.critical(self, "Error", "Usuario o contraseña incorrectos.")
