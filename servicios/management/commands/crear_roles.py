from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from erp.roles import ROLES


class Command(BaseCommand):
    help = "Crea los roles necesarios para AutoCore ERP."

    def handle(self, *args, **options):
        for rol in ROLES:
            grupo, creado = Group.objects.get_or_create(name=rol)

            if creado:
                self.stdout.write(f"Rol creado: {grupo.name}")
            else:
                self.stdout.write(f"Rol existente: {grupo.name}")

        self.stdout.write("Configuración de roles completada.")