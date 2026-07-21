import os
import time
from auth_manager import AuthManager

def run_tests():
    if os.path.exists("rag_auth.db"):
        os.remove("rag_auth.db")
        print("🧹 Base de datos previa eliminada.\n")

    auth = AuthManager()

    print("--- 1. PRUEBA DE REGISTRO ---")
    auth.register_user("admin_user", "Admin1234!", "administrador")
    auth.register_user("student_user", "Student1234!", "estudiante")
    
    auth.register_user("admin_user", "OtraClave123!", "administrador")

    print("\n--- 2. PRUEBA DE AUTENTICACIÓN CORRECTA ---")
    user, msg = auth.authenticate("student_user", "Student1234!")
    if user:
        print(f"✅ Login exitoso: {user['username']} | Rol: {user['role']}")
    else:
        print(f"❌ Error inesperado: {msg}")

    print("\n--- 3. PRUEBA DE MATRIZ DE PERMISOS ---")
    perms = auth.get_permissions("estudiante")
    print(f"📋 Permisos para rol 'estudiante': {perms}")

    print("\n--- 4. PRUEBA DE BLOQUEO POR INTENTOS FALLIDOS ---")
    print("Intentando contraseñas erróneas para 'student_user'...")
    
    _, msg1 = auth.authenticate("student_user", "ClaveErronea1")
    print(f"Intento 1: {msg1}")
    
    _, msg2 = auth.authenticate("student_user", "ClaveErronea2")
    print(f"Intento 2: {msg2}")
    
    _, msg3 = auth.authenticate("student_user", "ClaveErronea3")
    print(f"Intento 3: {msg3}")

    print("\nIntentando acceder con la contraseña CORRECTA mientras está bloqueado:")
    _, msg_blocked = auth.authenticate("student_user", "Student1234!")
    print(f"Resultado: {msg_blocked}")

if __name__ == "__main__":
    run_tests()