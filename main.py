import sys
from PyQt6.QtWidgets import QApplication
from ui.login import LoginWindow
from ui.dashboard import DashboardWindow
from db.conexion import crear_tablas
from utils.estilos import estilo_global


dashboard = None  # referencia global para evitar que se cierre


def abrir_dashboard(usuario, rol):
    global dashboard
    dashboard = DashboardWindow(usuario, rol)
    dashboard.show()


if __name__ == "__main__":
    crear_tablas()

    app = QApplication(sys.argv)
    app.setStyleSheet(estilo_global())

    login = LoginWindow(abrir_dashboard)
    login.show()

    sys.exit(app.exec())

