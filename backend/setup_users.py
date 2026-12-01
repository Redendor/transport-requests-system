import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from transport.models import CustomUser

def create_or_reset_user(username, password, role, first_name, last_name):
    user, created = CustomUser.objects.get_or_create(username=username)
    user.set_password(password)
    user.role = role
    user.first_name = first_name
    user.last_name = last_name
    user.is_staff = (role == 'ADMINISTRADOR')
    user.is_superuser = (role == 'ADMINISTRADOR' and username == 'admin')
    user.save()
    if created:
        print(f"User {username} created as {role}.")
    else:
        print(f"User {username} password reset and role updated to {role}.")

if __name__ == "__main__":
    create_or_reset_user('admin', 'admin123', 'ADMINISTRADOR', 'Sistema', 'Admin')
    create_or_reset_user('9999', '123456', 'SOLICITANTE', 'João', 'Solicitante')
    create_or_reset_user('8888', '123456', 'CONTROLADOR', 'Maria', 'Controladora')
