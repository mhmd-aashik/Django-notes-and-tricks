# Django Models - Complete Guide

This directory contains comprehensive examples and explanations of Django Models.

## Table of Contents

1. [Field Types](#field-types)
2. [Model Options](#model-options)
3. [Model Methods](#model-methods)
4. [Examples](#examples)

---

## Field Types

### String Fields

#### CharField

```python
# Short text fields
name = models.CharField(max_length=100)
title = models.CharField(max_length=200, help_text="Book title")
slug = models.CharField(max_length=50, unique=True)
```

#### TextField

```python
# Long text fields
description = models.TextField()
biography = models.TextField(blank=True, help_text="Author biography")
```

#### SlugField

```python
# URL-friendly strings
slug = models.SlugField(max_length=50, unique=True)
```

#### EmailField

```python
# Email addresses
email = models.EmailField(unique=True)
contact_email = models.EmailField(blank=True, null=True)
```

#### URLField

```python
# URLs
website = models.URLField(blank=True)
profile_url = models.URLField(max_length=200)
```

---

### Numeric Fields

#### IntegerField

```python
age = models.IntegerField()
quantity = models.IntegerField(default=0)
rating = models.IntegerField(choices=[(1, 'Poor'), (2, 'Fair'), (3, 'Good'), (4, 'Very Good'), (5, 'Excellent')])
```

#### PositiveIntegerField

```python
view_count = models.PositiveIntegerField(default=0)
stock = models.PositiveIntegerField()
```

#### DecimalField

```python
# Fixed precision decimal
price = models.DecimalField(max_digits=10, decimal_places=2)
# max_digits: total digits
# decimal_places: digits after decimal
```

#### FloatField

```python
rating = models.FloatField()
temperature = models.FloatField(null=True, blank=True)
```

---

### Date and Time Fields

#### DateField

```python
birth_date = models.DateField()
publication_date = models.DateField()
```

#### DateTimeField

```python
created_at = models.DateTimeField(auto_now_add=True)
updated_at = models.DateTimeField(auto_now=True)
published_at = models.DateTimeField(null=True, blank=True)

# auto_now_add: Set when created
# auto_now: Update on every save
```

#### TimeField

```python
start_time = models.TimeField()
duration = models.TimeField()
```

---

### Boolean Fields

#### BooleanField

```python
is_active = models.BooleanField(default=True)
is_featured = models.BooleanField(default=False)
is_verified = models.BooleanField(default=False)
```

#### NullBooleanField

```python
# Allows None, True, False
is_approved = models.NullBooleanField(default=None)
```

---

### File Fields

#### FileField

```python
document = models.FileField(upload_to='documents/')
pdf = models.FileField(upload_to='pdfs/%Y/%m/%d/')
```

#### ImageField

```python
photo = models.ImageField(upload_to='photos/')
cover = models.ImageField(upload_to='covers/', height_field='cover_height', width_field='cover_width')

# Requires Pillow: pip install pillow
```

---

### Relationship Fields

See `02-relationships/` directory for detailed examples.

#### ForeignKey

```python
author = models.ForeignKey('Author', on_delete=models.CASCADE)
category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
```

#### ManyToManyField

```python
tags = models.ManyToManyField('Tag')
authors = models.ManyToManyField(Author, related_name='collaborations')
```

#### OneToOneField

```python
profile = models.OneToOneField('UserProfile', on_delete=models.CASCADE)
```

---

## Field Options

### Common Options

```python
# Allow empty in forms
description = models.TextField(blank=True)

# Allow NULL in database
published_at = models.DateTimeField(null=True)

# Both blank and null
optional_field = models.CharField(max_length=50, blank=True, null=True)

# Default value
is_active = models.BooleanField(default=True)

# Unique constraint
email = models.EmailField(unique=True)

# Database index (faster queries)
slug = models.CharField(max_length=50, db_index=True)

# Verbose name for admin
name = models.CharField(max_length=100, verbose_name='Full Name')

# Help text
email = models.EmailField(help_text='Enter a valid email address')

# Choices (dropdown options)
status = models.CharField(
    max_length=20,
    choices=[
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ],
    default='draft'
)
```

---

## Model Options (Meta Class)

```python
class Book(models.Model):
    title = models.CharField(max_length=200)

    class Meta:
        # Database table name
        db_table = 'my_books'

        # Default ordering
        ordering = ['-created_at', 'title']

        # Admin interface names
        verbose_name = 'Book'
        verbose_name_plural = 'Books'

        # Permissions
        permissions = [
            ('can_edit_book', 'Can edit book details'),
        ]

        # Unique together
        unique_together = [['title', 'author']]

        # Database indexes
        indexes = [
            models.Index(fields=['title', 'created_at']),
        ]
```

---

## Model Methods

### **str** Method

```python
def __str__(self):
    return self.title
```

### **repr** Method

```python
def __repr__(self):
    return f'<Book: {self.title}>'
```

### get_absolute_url

```python
def get_absolute_url(self):
    from django.urls import reverse
    return reverse('book_detail', kwargs={'pk': self.pk})
```

### Custom Methods

```python
def get_formatted_price(self):
    return f"${self.price:.2f}"

def is_new(self):
    from datetime import date, timedelta
    return self.created_at > date.today() - timedelta(days=30)

def days_since_publication(self):
    from datetime import date
    return (date.today() - self.publication_date).days
```

### Model Manager

```python
class ActiveBookManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

class Book(models.Model):
    title = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    # Default manager
    objects = models.Manager()

    # Custom manager
    active_books = ActiveBookManager()
```

---

## Complete Example

See `models_example.py` for a complete working example.

### Usage

```python
# Create
book = Book.objects.create(
    title='Django for Beginners',
    author='John Doe',
    price=29.99
)

# Read
book = Book.objects.get(id=1)
all_books = Book.objects.all()
recent_books = Book.objects.filter(created_at__gte='2024-01-01')

# Update
book.price = 34.99
book.save()

# Delete
book.delete()
```

---

## Next Steps

- Learn about [Model Relationships](../02-relationships/README.md)
- Explore [QuerySet Operations](../03-querysets/README.md)
- Check [Advanced Features](../04-advanced/README.md)
