import csv
import os
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from companies.models import Company


class Command(BaseCommand):
    help = "Add simulation parameters in the database."

    def add_arguments(self, parser):
        parser.add_argument("path", type=str)
        parser.add_argument("company_id", type=int)

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            file = options["path"]
            company = Company.objects.get(id=options["company_id"])

            if not (os.path.isfile(file)):
                raise CommandError("File doesn't exist")
            with open(file) as simulation_params_file:
                self.stdout.write("Importing {}".format(file))
                reader = csv.DictReader(simulation_params_file)
                for r_index, row in enumerate(reader):
                    company.simulation_parameters.create(**row)
            self.stdout.write(
                self.style.SUCCESS("Successfully saved all simulation params")
            )
        except Exception as e:
            self.stdout.write(self.style.ERROR(e))
