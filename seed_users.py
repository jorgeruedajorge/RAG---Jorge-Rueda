from auth_manager import AuthManager

def seed_all_roles():
    auth = AuthManager()
    
    users_to_create = [
        ("admin_user", "Admin1234!", "administrador"),
        ("recruiter_user", "Recruiter1234!", "reclutador"),
        ("client_user", "Client1234!", "cliente"),
        ("student_user", "Student1234!", "estudiante"),
        ("general_user", "General1234!", "general")
    ]
    
    print("🌱 Registrando usuarios de prueba...")
    for username, password, role in users_to_create:
        try:
            auth.register_user(username, password, role)
            print(f"✅ Usuario '{username}' registrado con el rol '{role}'.")
        except Exception as e:
            print(f"⚠️ Omisión/Aviso para '{username}': {e}")

if __name__ == "__main__":
    seed_all_roles()