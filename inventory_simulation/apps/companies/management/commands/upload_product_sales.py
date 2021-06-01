import csv
import decimal
import os

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
import pandas as pd
from io import StringIO
from datetime import datetime

import ipdb
from companies.models import Product


class Command(BaseCommand):
    help = "Add products in the database."

    def add_arguments(self, parser):
        parser.add_argument("path", type=str)
        parser.add_argument("company_id", type=int)

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            file = options["path"]

            if not (os.path.isfile(file)):
                raise CommandError("File doesn't exist")

            custom_date_parser = lambda x: datetime.strptime(x, "%d/%m/%Y")
            p = pd.read_csv(file, parse_dates=['date'], date_parser=custom_date_parser)
            
            for index, row in p.iterrows():
                code = row["code"]
                product = self.get_product(code, options["company_id"])
                product.sales.create(
                    company_id=product.company.id,
                    quantity= max(row['quantity'],0),
                    date=row['date'],
                )
            self.stdout.write(self.style.SUCCESS("Successfully saved all products"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(e))

    def get_product(self, code, company_id):
        return Product.objects.get(code=code, company_id=company_id)
