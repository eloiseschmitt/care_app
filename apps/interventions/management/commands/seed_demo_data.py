from datetime import datetime, time, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.clients.models import Client
from apps.interventions.models import Intervention, InterventionStatus
from apps.workers.models import Worker

DEMO_PASSWORD = "DemoPass123!"


class Command(BaseCommand):
    help = "Create idempotent demo clients, workers, and interventions."

    @transaction.atomic
    def handle(self, *args, **options):
        clients = self.create_clients()
        workers = self.create_workers()
        created_interventions = self.create_interventions(clients, workers)

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data ready: "
                f"{len(clients)} clients, "
                f"{len(workers)} workers, "
                f"{len(created_interventions)} interventions.",
            ),
        )
        self.stdout.write(
            "Demo worker password: "
            f"{DEMO_PASSWORD} for aide1@example.com and aide2@example.com",
        )

    def create_clients(self):
        client_data = [
            {
                "first_name": "Alice",
                "last_name": "Martin",
                "address": "12 rue des Lilas, 75012 Paris",
                "phone_number": "0102030405",
                "notes": "Préfère les passages le matin.",
            },
            {
                "first_name": "Jean",
                "last_name": "Durand",
                "address": "8 avenue Victor Hugo, 69002 Lyon",
                "phone_number": "0405060708",
                "notes": "Contacter sa fille en cas d'urgence.",
            },
        ]
        clients = []
        for data in client_data:
            client, _created = Client.objects.update_or_create(
                first_name=data["first_name"],
                last_name=data["last_name"],
                defaults={
                    "address": data["address"],
                    "phone_number": data["phone_number"],
                    "notes": data["notes"],
                    "is_active": True,
                },
            )
            clients.append(client)
        return clients

    def create_workers(self):
        worker_data = [
            {
                "username": "aide1@example.com",
                "email": "aide1@example.com",
                "first_name": "Camille",
                "last_name": "Bernard",
                "phone_number": "0611111111",
            },
            {
                "username": "aide2@example.com",
                "email": "aide2@example.com",
                "first_name": "Nora",
                "last_name": "Petit",
                "phone_number": "0622222222",
            },
        ]
        workers = []
        for data in worker_data:
            user, created = User.objects.update_or_create(
                username=data["username"],
                defaults={
                    "email": data["email"],
                    "first_name": data["first_name"],
                    "last_name": data["last_name"],
                    "is_active": True,
                    "is_staff": False,
                    "is_superuser": False,
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save(update_fields=["password"])

            worker, _created = Worker.objects.update_or_create(
                user=user,
                defaults={
                    "phone_number": data["phone_number"],
                    "is_active": True,
                },
            )
            workers.append(worker)
        return workers

    def create_interventions(self, clients, workers):
        today = timezone.localdate()
        intervention_data = [
            (clients[0], workers[0], today, time(9, 0), "Aide au lever"),
            (clients[1], workers[0], today, time(11, 30), "Préparation du repas"),
            (clients[0], workers[1], today, time(15, 0), "Courses et vérification"),
            (clients[1], workers[1], today, time(18, 0), "Aide au coucher"),
            (
                clients[0],
                workers[0],
                today - timedelta(days=1),
                time(10, 0),
                "Passage de suivi à renseigner",
            ),
            (
                clients[1],
                workers[1],
                today - timedelta(days=2),
                time(14, 0),
                "Visite passée sans compte rendu",
            ),
        ]
        interventions = []
        for client, worker, day, scheduled_time, notes in intervention_data:
            scheduled_at = timezone.make_aware(
                datetime.combine(day, scheduled_time),
            )
            intervention, _created = Intervention.objects.update_or_create(
                client=client,
                worker=worker,
                scheduled_at=scheduled_at,
                defaults={
                    "status": InterventionStatus.SCHEDULED,
                    "notes": notes,
                },
            )
            interventions.append(intervention)
        return interventions
