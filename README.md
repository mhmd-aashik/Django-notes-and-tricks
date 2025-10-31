# Django ORM and Data Models - Complete Tutorial

Welcome to a comprehensive guide on Django ORM (Object-Relational Mapping) and Data Models. This tutorial covers everything from basic concepts to advanced techniques.

> **👋 New to Django ORM?** Start with **[START_HERE.md](START_HERE.md)** for a guided learning path!

## Table of Contents

1. [Introduction to Django ORM](#introduction)
2. [What are Data Models?](#what-are-data-models)
3. [Model Basics](#model-basics)
4. [Field Types](#field-types)
5. [Model Relationships](#model-relationships)
   - [One-to-One](#one-to-one)
   - [Many-to-One (ForeignKey)](#many-to-one)
   - [Many-to-Many](#many-to-many)
6. [QuerySet Operations](#queryset-operations)
7. [Advanced ORM Features](#advanced-features)
8. [Django Admin Site](#django-admin-site)
9. [Best Practices](#best-practices)

---

## Introduction to Django ORM {#introduction}

**ORM (Object-Relational Mapping)** is a technique that lets you interact with your database using Python classes and objects instead of writing raw SQL queries.

### Why Django ORM?

- **Database Independence**: Switch databases (PostgreSQL, MySQL, SQLite) without changing code
- **Security**: Built-in SQL injection protection
- **Pythonic**: Write queries using Python syntax
- **Time-Saving**: Less boilerplate code
- **Built-in Features**: Migrations, validation, admin interface

### How It Works

```
Python Code (Models)  →  Django ORM  →  SQL Queries  →  Database
                     ←              ←              ←
```

You define models in Python, and Django translates them to database tables automatically.

---

## What are Data Models? {#what-are-data-models}

A **Model** in Django is a Python class that:

- Represents a database table
- Defines fields (columns)
- Specifies relationships
- Contains business logic

### Basic Example

```python
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    publication_date = models.DateField()
    price = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return self.title
```

This simple model creates a database table with columns: `title`, `author`, `publication_date`, and `price`.

---

## Model Basics {#model-basics}

### Anatomy of a Model

```python
from django.db import models

class Product(models.Model):
    # Field definitions
    name = models.CharField(max_length=100)
    description = models.TextField()

    # Metadata
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    # String representation
    def __str__(self):
        return self.name

    # Custom methods
    def get_display_price(self):
        return f"${self.price:.2f}"
```

### Key Components

1. **Fields**: Define what data is stored
2. **Meta**: Configure model behavior
3. **Methods**: Add business logic
4. ****str****: Human-readable representation

---

## Field Types {#field-types}

Django provides many field types. See `01-models/field-types.md` for comprehensive examples.

### Common Field Types

| Field Type        | Purpose          | Example                                                        |
| ----------------- | ---------------- | -------------------------------------------------------------- |
| `CharField`       | Short text       | `name = models.CharField(max_length=50)`                       |
| `TextField`       | Long text        | `description = models.TextField()`                             |
| `IntegerField`    | Whole numbers    | `age = models.IntegerField()`                                  |
| `DecimalField`    | Precise decimals | `price = models.DecimalField(max_digits=5, decimal_places=2)`  |
| `BooleanField`    | True/False       | `is_active = models.BooleanField(default=True)`                |
| `DateField`       | Date only        | `birth_date = models.DateField()`                              |
| `DateTimeField`   | Date and time    | `created_at = models.DateTimeField(auto_now_add=True)`         |
| `EmailField`      | Email addresses  | `email = models.EmailField()`                                  |
| `URLField`        | URLs             | `website = models.URLField()`                                  |
| `ForeignKey`      | Many-to-One      | `author = models.ForeignKey(Author, on_delete=models.CASCADE)` |
| `ManyToManyField` | Many-to-Many     | `tags = models.ManyToManyField(Tag)`                           |

---

## Model Relationships {#model-relationships}

Understanding relationships is crucial for designing Django models effectively.

### Relationship Types

1. **One-to-One** - Each record in one table relates to ONE record in another
2. **Many-to-One (ForeignKey)** - Many records in one table relate to ONE in another
3. **Many-to-Many** - Multiple records in both tables can relate to each other

See `02-relationships/` directory for detailed examples.

---

## QuerySet Operations {#queryset-operations}

QuerySets are Django's way of querying the database. They are lazy (only execute when evaluated) and chainable.

### Basic Operations

```python
# Get all objects
books = Book.objects.all()

# Filter
books = Book.objects.filter(author='John Doe')
books = Book.objects.filter(price__lt=50)

# Get single object
book = Book.objects.get(id=1)
book = Book.objects.first()

# Create
book = Book.objects.create(title='Python Guide', author='John')

# Update
Book.objects.filter(id=1).update(price=29.99)

# Delete
Book.objects.filter(id=1).delete()
```

See `03-querysets/` directory for comprehensive examples.

---

## Advanced ORM Features {#advanced-features}

### Aggregation & Annotation

```python
from django.db.models import Avg, Count, Sum

# Calculate average
avg_price = Book.objects.aggregate(Avg('price'))

# Count related objects
authors = Author.objects.annotate(book_count=Count('book'))
```

### F() and Q() Expressions

```python
from django.db.models import F, Q

# Compare fields
books = Book.objects.filter(price__lt=F('cost_price'))

# Complex queries
books = Book.objects.filter(Q(author='John') | Q(author='Jane'))
```

See `04-advanced/` directory for more examples.

---

## Django Admin Site {#django-admin-site}

Django provides an automatic admin interface for managing your models. It's a powerful feature that lets you create, read, update, and delete objects through a web interface.

### Why Use Django Admin?

- **Rapid Development**: Get a working admin interface in minutes
- **No Frontend Code**: Fully functional without HTML/CSS/JS
- **Production Ready**: Secure and battle-tested
- **Highly Customizable**: Customize to match your needs

### Basic Setup

```python
# In your app's admin.py
from django.contrib import admin
from .models import Book, Author

admin.site.register(Book)
admin.site.register(Author)
```

Then create a superuser:
```bash
python manage.py createsuperuser
```

Access at: `http://localhost:8000/admin/`

### Key Features

- **Model Registration**: Register models to manage them in admin
- **List Display**: Customize what columns appear in list view
- **Filters**: Add filtering options for easy searching
- **Search**: Enable search across multiple fields
- **Inline Editing**: Edit related models on the same page
- **Custom Actions**: Create bulk operations
- **Permissions**: Fine-grained access control

See `05-admin/` directory for comprehensive examples and documentation.

---

## Best Practices {#best-practices}

1. **Use Meaningful Field Names**: `user_email` not `ue`
2. **Set Appropriate Max Length**: Avoid `CharField(max_length=10000)`
3. **Use Verbose Names**: Make admin interface readable
4. **Index Frequently Queried Fields**: `db_index=True`
5. **Use Related Names**: `author = ForeignKey(Author, related_name='books')`
6. **Handle Delete Cascades**: Choose appropriate `on_delete` options
7. **Add Timestamps**: `created_at`, `updated_at`
8. **Use Abstract Base Classes**: Share common fields

---

## Quick Links

- 🚀 **[QUICK_START.md](QUICK_START.md)** - Get up and running in 5 minutes
- 📦 **[INSTALLATION.md](INSTALLATION.md)** - Detailed installation guide
- 📋 **[CHEATSHEET.md](CHEATSHEET.md)** - Quick reference for common operations
- 💡 **[EXAMPLES/](EXAMPLES/)** - Complete working examples

## How to Use This Tutorial

1. **Quick Start**: Read [QUICK_START.md](QUICK_START.md) to get started immediately
2. **Installation**: Follow [INSTALLATION.md](INSTALLATION.md) if you need to set up Django
3. **Models**: Start with `01-models/` to understand basic models
4. **Relationships**: Move to `02-relationships/` for relationships
5. **QuerySets**: Explore `03-querysets/` for querying data
6. **Advanced**: Study `04-advanced/` for advanced features
7. **Admin Site**: Learn `05-admin/` for Django admin customization
8. **Examples**: Look at `EXAMPLES/` for complete working examples
9. **Reference**: Use [CHEATSHEET.md](CHEATSHEET.md) as a quick reference

## Resources

- [Django Official Documentation](https://docs.djangoproject.com/)
- [Django Models](https://docs.djangoproject.com/en/stable/topics/db/models/)
- [QuerySet API](https://docs.djangoproject.com/en/stable/ref/models/querysets/)

---

**Happy Learning!** 🚀
