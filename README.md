# Inventory Simulation 

### Environments 
- [Test Instance](https://inventorysimulation.herokuapp.com/)

## Requirements
- Python 3.8
- Pipenv
- Django 3
- Postgres

### Database Setup
Create Database named `inventory-simulation-dev` from postgres console.

### Environment variables
You can create a copy of `.env.template` file named `.env` and then update your env variables according to your setup (Database Connection String,secret,DJANGO_SETTINGS_MODULE)
```.env
export DJANGO_SETTINGS_MODULE='inventory_simulation.config.settings.django'
export DEBUG=on
export SECRET_KEY='secrete key'
export DATABASE_URL=psql://postgres:postgres@localhost:5432/inventory-simulation-dev
```

### Setup Project
- Clone this repository and import it in *PyCharm IDE*.
- Install **pipenv**:

  ```
  pip install pipenv
  ```
  
- Get into *pipenv shell*:

  ```
  pipenv shell
  ```
  
- Install Dependencies:

  ```
  pipenv install
  ```
  
- Install Development Dependencies:

  ```
  pipenv install --dev
  ```
- Run migrations
  ```bash
  python manage.py migrate
  ``` 
- Run local server:

  ```
  python manage.py runserver
  ```
### Data import through CLI
1. Get company ID from Django admin and refer [CSV upload templates](/../master/upload_csv_templates)
2. Import products
```bash
$ python manage.py upload_products path_to_csv company_id

Example:
$ python manage.py upload_products Documents/inventory_simulation/nestle_products.csv 1
```
3. Import product history/sales
```bash
$ python manage.py upload_product_sales path_to_csv company_id
```
4. Import product parameters
```bash
$python manage.py upload_product_parameters path_to_csv company_id
```
5. Import simulation parameters
```bash
$python manage.py upload_simulation_parameters path_to_csv company_id
```
## FAQ

1. if you get following issue
```bash
django.db.migrations.exceptions.InconsistentMigrationHistory: Migration admin.0001_initial is applied before its dependency users.0001_initial on database 'default'.
```

##### Solution: 
- Delete database and recreate
- Execute following 
    -  ``` $ python manage.py migrate```
