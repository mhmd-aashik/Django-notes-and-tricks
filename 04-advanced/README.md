# Advanced Django ORM Features

This section covers advanced Django ORM features and techniques.

## Table of Contents

1. [F() Expressions](#f-expressions)
2. [Q() Objects](#q-objects)
3. [Prefetch and Select Related](#prefetch)
4. [Subqueries](#subqueries)
5. [Database Functions](#db-functions)
6. [Transactions](#transactions)
7. [Custom Managers](#managers)
8. [Custom QuerySets](#querysets)
9. [Raw SQL](#raw-sql)

---

## F() Expressions {#f-expressions}

Perform database-level operations without loading objects into Python.

### Basic Usage

```python
from django.db.models import F

# Compare fields
books = Book.objects.filter(price__gt=F('cost'))

# Update with F expressions
Book.objects.update(price=F('price') * 1.1)  # Increase by 10%

# More complex operations
Book.objects.update(
    total_price=F('price') + F('shipping_cost'),
    final_price=F('price') * F('discount')
)
```

### Benefits

- **Performance**: Operations happen in database
- **Atomicity**: Avoids race conditions
- **Efficiency**: No need to load objects

See `f_expressions_example.py` for complete examples.

---

## Q() Objects {#q-objects}

Build complex queries with OR, AND, NOT logic.

```python
from django.db.models import Q

# OR
books = Book.objects.filter(Q(author='John') | Q(author='Jane'))

# AND
books = Book.objects.filter(Q(price__lt=50) & Q(is_active=True))

# NOT
books = Book.objects.filter(~Q(author='John'))

# Complex
books = Book.objects.filter(
    Q(author='John') | Q(author='Jane'),
    Q(price__lt=50) | Q(is_featured=True)
)
```

See `q_objects_example.py` for detailed examples.

---

## Prefetch and Select Related {#prefetch}

Optimize database queries to avoid N+1 problems.

### select_related (ForeignKey, OneToOne)

```python
# Without - N+1 queries
books = Book.objects.all()
for book in books:
    print(book.author.name)  # Extra query each time!

# With - 1 query
books = Book.objects.select_related('author').all()
for book in books:
    print(book.author.name)  # No extra queries!
```

### prefetch_related (ManyToMany, Reverse FK)

```python
# Without - N+1 queries
books = Book.objects.all()
for book in books:
    print(book.tags.all())  # Extra query each time!

# With - 2 queries
books = Book.objects.prefetch_related('tags').all()
for book in books:
    print(book.tags.all())  # No extra queries!
```

See `performance_example.py` for complete guide.

---

## Subqueries {#subqueries}

Use values from one query as input to another.

### Exists

```python
from django.db.models import Exists, OuterRef

expensive_books = Book.objects.filter(price__gt=50)
authors_with_expensive = Author.objects.filter(
    Exists(expensive_books.filter(author=OuterRef('pk')))
)
```

### Subquery

```python
from django.db.models import Subquery, OuterRef

recent_books = Book.objects.filter(
    author=OuterRef('pk')
).order_by('-publication_date')[:1]

authors = Author.objects.annotate(
    latest_book=Subquery(
        recent_books.values('title')[:1]
    )
)
```

See `subqueries_example.py` for complete examples.

---

## Database Functions {#db-functions}

Use database functions in queries.

### Common Functions

```python
from django.db.models import Lower, Upper, Length, Coalesce

# Lowercase
authors = Author.objects.annotate(
    lower_name=Lower('name')
)

# Length
books = Book.objects.annotate(
    title_length=Length('title')
).order_by('-title_length')

# Coalesce
books = Book.objects.annotate(
    display_price=Coalesce('sale_price', 'regular_price')
)
```

See `db_functions_example.py` for more functions.

---

## Transactions {#transactions}

Ensure database consistency with transactions.

```python
from django.db import transaction

# Decorator
@transaction.atomic
def create_book_with_author():
    author = Author.objects.create(name='John', email='john@example.com')
    book = Book.objects.create(title='Guide', author=author, price=29.99)
    # Both succeed or both fail

# Context manager
with transaction.atomic():
    author = Author.objects.create(name='John', email='john@example.com')
    book = Book.objects.create(title='Guide', author=author, price=29.99)
```

See `transactions_example.py` for complete guide.

---

## Custom Managers {#managers}

Create reusable query logic.

```python
class ActiveBookManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

class Book(models.Model):
    title = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    objects = models.Manager()  # Default
    active = ActiveBookManager()  # Custom

# Usage
Book.objects.all()  # All books
Book.active.all()  # Only active books
```

See `custom_managers_example.py` for more examples.

---

## Custom QuerySets {#querysets}

Chain custom query methods.

```python
class BookQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def cheap(self):
        return self.filter(price__lt=50)

    def recent(self):
        return self.filter(publication_date__year=2024)

class Book(models.Model):
    # ...
    objects = BookQuerySet.as_manager()

# Usage
Book.objects.active().cheap().recent()
```

See `custom_querysets_example.py` for complete guide.

---

## Raw SQL {#raw-sql}

Execute raw SQL when needed.

```python
# Raw SQL query
books = Book.objects.raw('SELECT * FROM books WHERE price > %s', [50])

# Extra annotations
books = Book.objects.extra(
    select={'is_recent': "publication_date > '2024-01-01'"}
).filter(is_recent=True)
```

See `raw_sql_example.py` for complete guide.

---

## Next Steps

- Review example files in this directory
- Practice with real Django projects
- Explore Django documentation for more features
