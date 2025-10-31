# Installation and Setup Guide

This guide will help you set up Django and run the examples in this tutorial.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Virtual environment tool (venv or virtualenv)

## Step 1: Create a Virtual Environment

```bash
# Create virtual environment
python3 -m venv myenv

# Activate virtual environment
# On macOS/Linux:
source myenv/bin/activate

# On Windows:
# myenv\Scripts\activate
```

## Step 2: Install Django

```bash
# Install latest Django
pip install django

# Or install specific version
pip install django==4.2.0

# Upgrade pip first if needed
pip install --upgrade pip
```

## Step 3: Create Django Project

```bash
# Create new project
django-admin startproject myproject

# Navigate to project
cd myproject

# Create new app
python manage.py startapp tutorial
```

## Step 4: Configure Settings

Add your app to `myproject/settings.py`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'tutorial',  # Add your app here
]
```

Configure database in `settings.py`:

```python
# SQLite (default, good for development)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# PostgreSQL (production)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'mydb',
        'USER': 'myuser',
        'PASSWORD': 'mypassword',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# MySQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'mydb',
        'USER': 'myuser',
        'PASSWORD': 'mypassword',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

## Step 5: Add Models

Create models in `tutorial/models.py`:

```python
from django.db import models

class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
```

## Step 6: Run Migrations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser for admin
python manage.py createsuperuser
```

## Step 7: Test Your Setup

```bash
# Run development server
python manage.py runserver

# Open browser to:
# http://127.0.0.1:8000/

# Access admin panel:
# http://127.0.0.1:8000/admin/
```

## Step 8: Create and Use Models

### Option 1: Using Django Shell

```bash
# Open Django shell
python manage.py shell
```

In the shell:

```python
from tutorial.models import Author, Book

# Create objects
author = Author.objects.create(name='John Doe', email='john@example.com')
book = Book.objects.create(title='Python Guide', author=author)

# Query objects
authors = Author.objects.all()
books = Book.objects.all()

# Exit shell
exit()
```

### Option 2: Using Python Scripts

Create `tutorial/scripts.py`:

```python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from tutorial.models import Author, Book

# Your code here
author = Author.objects.create(name='John Doe', email='john@example.com')
```

Run it:

```bash
python tutorial/scripts.py
```

### Option 3: Using Management Commands

Create `tutorial/management/commands/seed_data.py`:

```python
from django.core.management.base import BaseCommand
from tutorial.models import Author, Book

class Command(BaseCommand):
    help = 'Seed initial data'

    def handle(self, *args, **options):
        author = Author.objects.create(name='John Doe', email='john@example.com')
        book = Book.objects.create(title='Python Guide', author=author)
        self.stdout.write(self.style.SUCCESS('Data seeded successfully'))
```

Run it:

```bash
python manage.py seed_data
```

## Additional Packages (Optional)

### Development Tools

```bash
# Django Debug Toolbar (development only)
pip install django-debug-toolbar

# Django Extensions (includes shell_plus)
pip install django-extensions

# ipython (better shell)
pip install ipython
```

### Database Tools

```bash
# psycopg2 (PostgreSQL adapter)
pip install psycopg2-binary

# mysqlclient (MySQL adapter)
pip install mysqlclient

# Pillow (for ImageField)
pip install pillow
```

### Testing

```bash
# pytest-django (better testing)
pip install pytest pytest-django

# factory-boy (test data)
pip install factory-boy

# coverage (code coverage)
pip install coverage
```

## Project Structure

After setup, your project should look like:

```
myproject/
├── manage.py
├── myproject/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── tutorial/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── views.py
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py
│   └── scripts.py
├── db.sqlite3
└── myenv/
```

## Common Commands

```bash
# Create app
python manage.py startapp appname

# Make migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Show SQL for migrations
python manage.py sqlmigrate appname migration_number

# Show pending migrations
python manage.py showmigrations

# Collect static files
python manage.py collectstatic

# Create superuser
python manage.py createsuperuser

# Run tests
python manage.py test

# Django shell
python manage.py shell

# Shell with IPython (if installed)
python manage.py shell_plus

# Show SQL queries (with shell_plus)
python manage.py shell_plus --print-sql

# Check deployment settings
python manage.py check --deploy

# Generate sample data
python manage.py seed_data

# Run development server
python manage.py runserver

# Run on specific port
python manage.py runserver 8080

# Run on all interfaces
python manage.py runserver 0.0.0.0:8000
```

## Troubleshooting

### Migration Issues

```bash
# Reset database (WARNING: deletes all data!)
python manage.py flush

# Or delete db.sqlite3 and rerun migrations
rm db.sqlite3
python manage.py migrate
```

### Import Errors

Make sure:
1. Virtual environment is activated
2. Django is installed (`pip install django`)
3. App is in `INSTALLED_APPS` in settings.py

### Database Errors

```bash
# Check database connection
python manage.py dbshell

# In SQLite shell:
# .tables
# .schema table_name
# .quit
```

### Port Already in Use

```bash
# Use different port
python manage.py runserver 8080

# Or find and kill process
# On macOS/Linux:
lsof -ti:8000 | xargs kill

# On Windows:
# netstat -ano | findstr :8000
# taskkill /PID <PID> /F
```

## Next Steps

1. Follow the [QUICK_START.md](QUICK_START.md)
2. Read the main [README.md](README.md)
3. Explore example files in the tutorial directories
4. Practice with the [CHEATSHEET.md](CHEATSHEET.md)

## Additional Resources

- [Django Official Documentation](https://docs.djangoproject.com/)
- [Django Tutorial](https://docs.djangoproject.com/en/stable/intro/tutorial01/)
- [Python Documentation](https://docs.python.org/3/)
- [SQL Tutorial](https://www.w3schools.com/sql/)

Happy coding! 🚀

