from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from candidatos.models import Usuario


class Command(BaseCommand):
    help = "Consulta as permissões de contas existentes e pode ativar is_staff."

    def add_arguments(self, parser):
        parser.add_argument("emails", nargs="+", metavar="EMAIL")
        parser.add_argument("--promover", metavar="EMAIL", help="Ativa is_staff nessa conta.")

    @transaction.atomic
    def handle(self, *args, **options):
        emails = [email.strip().lower() for email in options["emails"]]
        promover = options["promover"]
        if promover is not None:
            promover = promover.strip().lower()
            emails.append(promover)

        emails = list(dict.fromkeys(emails))
        usuarios = Usuario.objects.in_bulk(emails, field_name="email")
        faltantes = [email for email in emails if email not in usuarios]
        if faltantes:
            raise CommandError("Contas não encontradas: " + ", ".join(faltantes))

        if promover is not None:
            usuario = usuarios[promover]
            if not usuario.is_staff:
                usuario.is_staff = True
                usuario.save(update_fields=["is_staff"])

        for email in emails:
            usuario = usuarios[email]
            self.stdout.write(
                f"{usuario.email}  is_staff={usuario.is_staff}  is_superuser={usuario.is_superuser}"
            )
