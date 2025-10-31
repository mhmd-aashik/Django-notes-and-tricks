# Quick Start Guide - Django ORM

This quick start guide will get you up and running with Django ORM in minutes.

## Installation

```bash
# Install Django
pip install django

# Create a new Django project
django-admin startproject myproject
cd myproject

# Create a new app
python manage.py startapp tutorial

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start development server
python manage.py runserver
```

## Setting Up Models

In `tutorial/models.py`:

```python
from django.db import models

class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    publication_date = models.DateField()

    def __str__(self):
        return self.title
```

## Basic CRUD Operations

### Create

```python
# Create an author
author = Author.objects.create(
    name='John Doe',
    email='john@example.com'
)

# Create a book
book = Book.objects.create(
    title='Python Guide',
    isbn='978-1234567890',
    author=author,
    price=29.99,
    publication_date='2024-01-15'
)
```

### Read

```python
# Get all
authors = Author.objects.all()

# Get one
author = Author.objects.get(id=1)
author = Author.objects.get(email='john@example.com')

# Filter
active_books = Book.objects.filter(is_active=True)
cheap_books = Book.objects.filter(price__lt=50)

# First
first_author = Author.objects.first()

# Count
total_books = Book.objects.count()
```

### Update

```python
# Update single object
book = Book.objects.get(id=1)
book.price = 34.99
book.save()

# Update multiple objects
Book.objects.filter(is_active=True).update(price=29.99)
```

### Delete

```python
# Delete single object
book = Book.objects.get(id=1)
book.delete()

# Delete multiple objects
Book.objects.filter(is_active=False).delete()
```

## Relationships

### ForeignKey (Many-to-One)

```python
# Forward relationship
book.author.name  # Access author from book

# Backward relationship
author.books.all()  # Get all books by author
author.books.count()  # Count books
```

### Many-to-Many

```python
# Add tags to book
book.tags.add(tag1, tag2)
book.tags.remove(tag1)
book.tags.all()

# Get books with specific tag
books = Book.objects.filter(tags__name='Python')
```

## Filtering

```python
# Text search
books = Book.objects.filter(title__icontains='python')

# Comparison
books = Book.objects.filter(price__gt=50)
books = Book.objects.filter(price__lt=50)

# Date
books = Book.objects.filter(publication_date__year=2024)

# Multiple conditions
books = Book.objects.filter(
    author__name='John',
    price__lt=50
)

# OR conditions
from django.db.models import Q
books = Book.objects.filter(
    Q(author='John') | Q(author='Jane')
)
```

## Aggregation

```python
from django.db.models import Avg, Count, Max, Min, Sum

# Count
total_books = Book.objects.count()

# Average
avg_price = Book.objects.aggregate(Avg('price'))

# Group by
author_stats = Author.objects.annotate(
    book_count=Count('books')
)
```

## Performance Optimization

```python
# Use select_related for ForeignKey
books = Book.objects.select_related('author').all()

# Use prefetch_related for ManyToMany
books = Book.objects.prefetch_related('tags').all()

# Both together
books = Book.objects.select_related(
    'author'
).prefetch_related(
    'tags'
).all()
```

## Next Steps

1. Read the main [README.md](README.md) for overview
2. Explore [01-models/](01-models/) for detailed model information
3. Study [02-relationships/](02-relationships/) for relationship types
4. Learn [03-querysets/](03-querysets/) for querying data
5. Master [04-advanced/](04-advanced/) for advanced features

## Common Patterns

### Get or Create

```python
author, created = Author.objects.get_or_create(
    email='john@example.com',
    defaults={'name': 'John Doe'}
)
```

### Update or Create

```python
book, created = Book.objects.update_or_create(
    isbn='978-1234567890',
    defaults={'title': 'Updated Title', 'price': 34.99}
)
```

### Bulk Create

```python
Author.objects.bulk_create([
    Author(name='Author 1', email='author1@example.com'),
    Author(name='Author 2', email='author2@example.com'),
])
```

## Useful Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Django shell
python manage.py shell

# Show SQL queries
python manage.py shell --settings=myproject.settings
```

## Helpful Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django ORM Cheat Sheet](https://docs.djangoproject.com/en/stable/ref/models/querysets/)
- [Model Field Reference](https://docs.djangoproject.com/en/stable/ref/models/fields/)

Happy Coding! 🚀
