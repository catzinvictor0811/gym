import sqlite3
import os
import sys

DB_FILE = "wild_dog_gym.db"


def ruta_db():
    """
    Retorna la ruta correcta de la base de datos.
    Funciona tanto en modo normal como en .exe
    """
    if getattr(sys, 'frozen', False):
        # Si está empaquetado como EXE
        base_path = os.path.dirname(sys.executable)
    else:
        # Si está en modo normal (python main.py)
        base_path = os.path.dirname(os.path.abspath(__file__))

    carpeta_db = os.path.join(base_path, "db")
    os.makedirs(carpeta_db, exist_ok=True)

    return os.path.join(carpeta_db, DB_FILE)


def get_connection():
    db_path = ruta_db()
    conn = sqlite3.connect(db_path)
    return conn


def crear_tablas():
    conn = get_connection()
    cursor = conn.cursor()

    # -----------------------------
    # TABLA USUARIOS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    """)

    # -----------------------------
    # TABLA CLIENTES
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            telefono TEXT,
            correo TEXT,
            direccion TEXT,
            fecha_registro TEXT NOT NULL
        )
    """)

    # -----------------------------
    # TABLA MEMBRESIAS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS membresias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            monto REAL NOT NULL,
            fecha_inicio TEXT NOT NULL,
            fecha_fin TEXT NOT NULL,
            estado TEXT NOT NULL,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        )
    """)

    # -----------------------------
    # TABLA PAGOS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pagos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            tipo_membresia TEXT NOT NULL,
            monto REAL NOT NULL,
            metodo_pago TEXT NOT NULL,
            fecha_pago TEXT NOT NULL,
            fecha_inicio TEXT NOT NULL,
            fecha_fin TEXT NOT NULL,
            descripcion TEXT,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        )
    """)

    # -----------------------------
    # TABLA ASISTENCIAS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS asistencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            fecha_hora TEXT NOT NULL,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        )
    """)

    # -----------------------------
    # USUARIO ADMIN DEFAULT
    # -----------------------------
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO usuarios (usuario, password, rol)
            VALUES ('admin', '1234', 'ADMIN')
        """)

    conn.commit()
    conn.close()
