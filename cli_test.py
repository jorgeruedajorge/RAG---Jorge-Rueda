from auth_manager import AuthManager

def main():
    auth = AuthManager()

    print("=== REGISTRO INICIAL DE PRUEBA ===")
    try:
        auth.register_user("jorge_admin", "AdminPass123!", "administrador")
        auth.register_user("estudiante1", "Estudiante123!", "estudiante")
    except Exception as e:
        print(e)

    print("\n=== INTERFAZ DE AUTENTICACIÓN POR CONSOLA ===")
    user_input = input("Usuario: ")
    pass_input = input("Contraseña: ")

    user, msg = auth.authenticate(user_input, pass_input)

    if user:
        print(f"\n✅ Bienvenid@, {user['username']} [Rol: {user['role']}]")
        permissions = auth.get_permissions(user["role"])
        print("📋 Tus permisos son:")
        for res, level in permissions.items():
            print(f"  - {res.capitalize()}: {level}")
    else:
        print(f"\n❌ Error de acceso: {msg}")

if __name__ == "__main__":
    main()