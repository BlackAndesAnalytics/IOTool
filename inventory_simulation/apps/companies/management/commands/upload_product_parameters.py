import csv
import os
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from companies.models import Product, Company


def get_product(row) -> dict:
    return {
        "code" : row["code"],
        "description": row["description"]
    }

def get_planning_parameters(row) -> dict:
    return {
        "lead_time": row["lead_time"],
        "lead_time_std": row["lead_time_std"],
        "lot_size_multiple": row["lot_size_multiple"],
        "review_period_days": row["review_period_days"],
        "volume": row["volume"],
        "fixed_stock": row["fixed_stock"],
        "current_days_of_supply": row["current_days_of_supply"],
        "current_service_level": row["current_service_level"],
    }

def get_financial_parameters(row) -> dict:
    return {
        "unit_cost": row["unit_cost"], 
        "selling_price": row["selling_price"]
    }


class Command(BaseCommand):
    help = "Register products and parameters in the database."

    def add_arguments(self, parser):
        parser.add_argument("path", type=str)
        parser.add_argument("company_id", type=int)

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            file = options["path"]

            if not (os.path.isfile(file)):
                raise CommandError("File doesn't exist")
            
            with open(file) as product_params_file:

                self.stdout.write(f"Importing {file}")
                reader = csv.DictReader(product_params_file)
                
                company = Company.objects.get(id=options["company_id"])

                for r_index, row in enumerate(reader):
                    
                    #Register product
                    product = company.products.create(**get_product(row))
                    company_id = product.company.id

                    #Delete old parameters
                    product.planning_parameters.all().delete()
                    product.financial_parameters.all().delete()

                    #Register planning parameters
                    product.planning_parameters.create(
                        company_id= company_id, **get_planning_parameters(row)
                    )

                    #Register financial parameters
                    product.financial_parameters.create(
                        company_id= company_id, **get_financial_parameters(row)
                    )

            
            self.stdout.write(self.style.SUCCESS("Successfully saved all product parameters"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(e))
