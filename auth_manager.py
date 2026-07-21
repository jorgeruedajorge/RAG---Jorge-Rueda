import sqlite3
import bcrypt
from datetime import datetime, timedelta

DB_PATH = "rag_auth.db"
MAX_FAILED_ATTEMPTS = 10
LOCKOUT_MINUTES = 1

class AuthManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self):
        """Asegura que las tablas y roles base existan."""
        with open("schema.sql", "r", encoding="utf-8") as f:
            schema = f.read()
        with open("seed.sql", "r", encoding="utf-8") as f:
            seed = f.read()

        with self._get_connection() as conn:
            conn.executescript(schema)
            conn.executescript(seed)

    def log_event(self, username, action, details="", user_id=None):
        """Registra cada intento/acción en la tabla de auditoría."""
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO audit_events (user_id, username, action, details) VALUES (?, ?, ?, ?)",
                (user_id, username, action, details)
            )

    def register_user(self, username, password, role_name):
        """Registra un usuario con contraseña hasheada mediante bcrypt."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM roles WHERE name = ?", (role_name.lower(),))
        role = cursor.fetchone()
        if not role:
            conn.close()
            raise ValueError(f"El rol '{role_name}' no existe.")

        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, role_id) VALUES (?, ?, ?)",
                (username, hashed, role[0])
            )
            user_id = cursor.lastrowid
            conn.commit()
            self.log_event(username, "USER_REGISTERED", f"Rol: {role_name}", user_id=user_id)
            print(f"✅ Usuario '{username}' registrado exitosamente.")
        except sqlite3.IntegrityError:
            print(f"❌ Error: El usuario '{username}' ya existe.")
        finally:
            conn.close()

    def authenticate(self, username, password):
        """Verifica credenciales, aplica bloqueo temporal y audita la acción."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """SELECT u.id, u.password_hash, u.failed_attempts, u.lockout_until, u.is_active, r.name 
               FROM users u JOIN roles r ON u.role_id = r.id 
               WHERE u.username = ?""", 
            (username,)
        )
        user = cursor.fetchone()

        if not user:
            self.log_event(username, "LOGIN_FAILED", "Usuario no encontrado")
            conn.close()
            return None, "Credenciales inválidas."

        user_id, stored_hash, failed_attempts, lockout_until, is_active, role_name = user

        if not is_active:
            self.log_event(username, "LOGIN_BLOCKED", "Cuenta desactivada", user_id)
            conn.close()
            return None, "La cuenta está desactivada."

        if lockout_until:
            lockout_time = datetime.fromisoformat(lockout_until)
            if datetime.now() < lockout_time:
                remaining = int((lockout_time - datetime.now()).total_seconds() / 60) + 1
                self.log_event(username, "LOGIN_BLOCKED", f"Bloqueo activo por {remaining}m", user_id)
                conn.close()
                return None, f"Cuenta bloqueada por reintentos. Intente de nuevo en {remaining} min."
            else:
                # Resetear bloqueo si ya pasó el tiempo
                cursor.execute("UPDATE users SET failed_attempts = 0, lockout_until = NULL WHERE id = ?", (user_id,))
                conn.commit()

        if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
            cursor.execute("UPDATE users SET failed_attempts = 0, lockout_until = NULL WHERE id = ?", (user_id,))
            conn.commit()
            self.log_event(username, "LOGIN_SUCCESS", "Autenticación exitosa", user_id)
            conn.close()
            return {"id": user_id, "username": username, "role": role_name}, "OK"
        else:
            failed_attempts += 1
            if failed_attempts >= MAX_FAILED_ATTEMPTS:
                lockout_until_str = (datetime.now() + timedelta(minutes=LOCKOUT_MINUTES)).isoformat()
                cursor.execute(
                    "UPDATE users SET failed_attempts = ?, lockout_until = ? WHERE id = ?", 
                    (failed_attempts, lockout_until_str, user_id)
                )
                conn.commit()
                self.log_event(username, "ACCOUNT_LOCKED", f"Alcanzado límite de {MAX_FAILED_ATTEMPTS} intentos", user_id)
                conn.close()
                return None, f"Contraseña incorrecta. Se ha superado el máximo de intentos. Cuenta bloqueada por {LOCKOUT_MINUTES} minutos."
            else:
                cursor.execute("UPDATE users SET failed_attempts = ? WHERE id = ?", (failed_attempts, user_id))
                conn.commit()
                self.log_event(username, "LOGIN_FAILED", f"Intento fallido ({failed_attempts}/{MAX_FAILED_ATTEMPTS})", user_id)
                conn.close()
                return None, f"Contraseña incorrecta. Intentos restantes: {MAX_FAILED_ATTEMPTS - failed_attempts}"

    def get_permissions(self, role_name):
        """Consulta los permisos del rol especificado."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT resource, access_level 
               FROM permissions p JOIN roles r ON p.role_id = r.id 
               WHERE r.name = ?""", 
            (role_name.lower(),)
        )
        perms = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()
        return perms