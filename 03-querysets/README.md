# Django QuerySet Operations - Complete Guide

QuerySets are Django's way of querying the database. They are lazy (only execute when evaluated) and chainable.

## Table of Contents

1. [What are QuerySets?](#what-are-querysets)
2. [Basic Operations](#basic-operations)
3. [Filtering](#filtering)
4. [Ordering](#ordering)
5. [Slicing and Limiting](#slicing)
6. [Field Lookups](#field-lookups)
7. [Aggregation](#aggregation)
8. [Annotation](#annotation)
9. [Performance Optimization](#performance)
10. [Advanced Queries](#advanced)

---

## What are QuerySets? {#what-are-querysets}

**QuerySet** = a collection of database objects

### Key Features

1. **Lazy**: Queries execute only when evaluated
2. **Chainable**: Can combine multiple operations
3. **Iterable**: Can loop through results
4. **Cacheable**: Results cached after evaluation

### Example

```python
# Query not executed yet
books = Book.objects.all()

# Still not executed
books = books.filter(is_active=True)

# NOW query executes (iteration)
for book in books:
    print(book.title)
```

---

## Basic Operations {#basic-operations}

### CRUD Operations

```python
from django.db import models

# CREATE
book = Book.objects.create(title='Python Guide', author='John Doe')
# OR
book = Book(title='Python Guide', author='John Doe')
book.save()

# READ
all_books = Book.objects.all()  # Get all
book = Book.objects.get(id=1)  # Get one (raises exception if not found)
book = Book.objects.filter(id=1).first()  # Get one or None

# UPDATE
book.title = 'New Title'
book.save()
# OR
Book.objects.filter(id=1).update(title='New Title')

# DELETE
book.delete()
# OR
Book.objects.filter(id=1).delete()
```

See `crud_examples.py` for complete examples.

---

## Filtering {#filtering}

### Basic Filtering

```python
# Filter with conditions
books = Book.objects.filter(is_active=True)
cheap_books = Book.objects.filter(price__lt=50)

# Exclude
active_books = Book.objects.exclude(is_published=False)

# Multiple conditions (AND)
books = Book.objects.filter(author='John', price__lt=50)

# Chaining
books = Book.objects.filter(is_active=True).filter(price__lt=50)
```

### Using Q Objects (OR, AND, NOT)

```python
from django.db.models import Q

# OR conditions
books = Book.objects.filter(Q(author='John') | Q(author='Jane'))

# AND conditions
books = Book.objects.filter(Q(author='John') & Q(price__lt=50))

# NOT conditions
books = Book.objects.filter(~Q(author='John'))

# Complex combinations
books = Book.objects.filter(
    Q(author='John') | Q(author='Jane'),
    Q(price__lt=50) | Q(is_featured=True)
)
```

See `filtering_examples.py` for detailed examples.

---

## Ordering {#ordering}

```python
# Single field
books = Book.objects.order_by('title')

# Descending order
books = Book.objects.order_by('-price')

# Multiple fields
books = Book.objects.order_by('author', '-price')

# Case-insensitive
books = Book.objects.order_by('title__lower')

# Random order
books = Book.objects.order_by('?')

# Default ordering in model
class Meta:
    ordering = ['title']  # Applied to all queries
```

---

## Slicing and Limiting {#slicing}

```python
# First N records
books = Book.objects.all()[:5]

# Skip first N
books = Book.objects.all()[5:]

# Range
books = Book.objects.all()[5:10]

# Methods
books = Book.objects.first()  # First object
books = Book.objects.last()  # Last object
books = Book.objects.latest('created_at')  # Latest by field
books = Book.objects.earliest('created_at')  # Earliest by field
```

---

## Field Lookups {#field-lookups}

### Exact

```python
books = Book.objects.filter(title='Python Guide')  # Case-sensitive
books = Book.objects.filter(title__exact='Python Guide')
books = Book.objects.filter(title__iexact='python guide')  # Case-insensitive
```

### Comparison

```python
# Greater than
books = Book.objects.filter(price__gt=50)

# Greater than or equal
books = Book.objects.filter(price__gte=50)

# Less than
books = Book.objects.filter(price__lt=50)

# Less than or equal
books = Book.objects.filter(price__lte=50)

# Range
books = Book.objects.filter(price__range=(20, 50))
```

### Text

```python
# Contains
books = Book.objects.filter(title__contains='Python')

# Case-insensitive contains
books = Book.objects.filter(title__icontains='python')

# Starts with
books = Book.objects.filter(title__startswith='Python')

# Ends with
books = Book.objects.filter(title__endswith='Guide')

# Regular expression
books = Book.objects.filter(title__regex=r'^P')
```

### Date/Time

```python
from datetime import date, datetime

# Year
books = Book.objects.filter(publication_date__year=2024)

# Month
books = Book.objects.filter(publication_date__month=1)

# Day
books = Book.objects.filter(publication_date__day=15)

# Week
books = Book.objects.filter(publication_date__week=20)

# Date range
books = Book.objects.filter(publication_date__gte=date(2024, 1, 1))
```

### Null

```python
# Is null
books = Book.objects.filter(description__isnull=True)

# Is not null
books = Book.objects.filter(description__isnull=False)
```

### Choice

```python
# In list
books = Book.objects.filter(author__in=['John', 'Jane'])

# Not in list
books = Book.objects.exclude(author__in=['John', 'Jane'])
```

---

## Aggregation {#aggregation}

Aggregations compute values from multiple rows.

### Common Aggregations

```python
from django.db.models import Avg, Count, Max, Min, Sum

# Count
total_books = Book.objects.count()

# Average
avg_price = Book.objects.aggregate(Avg('price'))

# Maximum
max_price = Book.objects.aggregate(Max('price'))

# Minimum
min_price = Book.objects.aggregate(Min('price'))

# Sum
total_value = Book.objects.aggregate(Sum('price'))

# Multiple aggregations
stats = Book.objects.aggregate(
    total=Count('id'),
    avg_price=Avg('price'),
    max_price=Max('price'),
    min_price=Min('price')
)
```

See `aggregation_examples.py` for complete examples.

---

## Annotation {#annotation}

Annotations add calculated fields to each object.

```python
from django.db.models import Count, Avg, Sum

# Add count of related objects
authors = Author.objects.annotate(book_count=Count('books'))

# Add average
books = Book.objects.annotate(avg_review=Avg('reviews__rating'))

# Multiple annotations
authors = Author.objects.annotate(
    book_count=Count('books'),
    total_pages=Sum('books__pages')
)
```

See `annotation_examples.py` for detailed examples.

---

## Performance Optimization {#performance}

### select_related (ForeignKey, OneToOne)

```python
# Without select_related - N+1 queries
books = Book.objects.all()
for book in books:
    print(book.author.name)  # Extra query for each book!

# With select_related - 1 query
books = Book.objects.select_related('author').all()
for book in books:
    print(book.author.name)  # No extra queries!
```

### prefetch_related (ManyToMany, Reverse ForeignKey)

```python
# Without prefetch_related - N+1 queries
books = Book.objects.all()
for book in books:
    print(book.authors.all())  # Extra query for each book!

# With prefetch_related - 2 queries
books = Book.objects.prefetch_related('authors').all()
for book in books:
    print(book.authors.all())  # No extra queries!
```

### Only and Defer

```python
# Only load specific fields
books = Book.objects.only('title', 'price')

# Load all fields except specified
books = Book.objects.defer('description')
```

---

## Advanced Queries {#advanced}

### Related Field Queries

```python
# Filter by related field
books = Book.objects.filter(author__name='John')

# Multiple levels
books = Book.objects.filter(author__country__name='USA')

# Exists
books_with_author = Book.objects.filter(author__isnull=False)
```

### Subqueries

```python
from django.db.models import OuterRef, Subquery, Exists

# Books with author who has written more than 10 books
authors_with_many_books = Author.objects.annotate(
    book_count=Count('books')
).filter(book_count__gt=10)

books = Book.objects.filter(author__in=authors_with_many_books)
```

### F() Expressions (Database-level operations)

```python
from django.db.models import F

# Compare fields
books = Book.objects.filter(price__gt=F('cost'))

# Update with F()
Book.objects.update(price=F('price') * 1.1)  # Increase by 10%
```

See `advanced_queries.py` for complete examples.

---

## Common Patterns

### Get or Create

```python
book, created = Book.objects.get_or_create(
    title='Python Guide',
    defaults={'author': 'John Doe', 'price': 29.99}
)
```

### Update or Create

```python
book, created = Book.objects.update_or_create(
    title='Python Guide',
    defaults={'price': 34.99}
)
```

### Bulk Operations

```python
# Bulk create
Book.objects.bulk_create([
    Book(title='Book 1', author='Author 1'),
    Book(title='Book 2', author='Author 2'),
])

# Bulk update
books = Book.objects.filter(is_active=True)
for book in books:
    book.price *= 1.1
Book.objects.bulk_update(books, ['price'])
```

---

## Next Steps

- Review [Advanced Features](../04-advanced/README.md)
- See example files in this directory
- Practice with real Django models
