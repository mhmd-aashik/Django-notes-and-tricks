"""
Complete CRUD (Create, Read, Update, Delete) Examples

Demonstrates all basic database operations in Django ORM.
"""

from django.db import models
from django.utils import timezone


# Sample Models
class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='books')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    publication_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title


# ============================================================
# CREATE OPERATIONS
# ============================================================

"""
# Method 1: create() - Creates and saves in one step
author = Author.objects.create(
    name='John Doe',
    email='john@example.com',
    bio='Famous author',
    is_active=True
)

# Method 2: Object instantiation then save()
author = Author(
    name='Jane Smith',
    email='jane@example.com',
    bio='Writer and blogger',
    is_active=True
)
author.save()

# Method 3: get_or_create() - Get if exists, create if not
author, created = Author.objects.get_or_create(
    email='john@example.com',
    defaults={
        'name': 'John Doe',
        'bio': 'Famous author'
    }
)
# created = True if object was created, False if retrieved

# Method 4: update_or_create() - Update if exists, create if not
author, created = Author.objects.update_or_create(
    email='john@example.com',
    defaults={
        'name': 'John Doe Updated',
        'bio': 'Updated bio'
    }
)

# Method 5: bulk_create() - Create multiple objects at once
authors = Author.objects.bulk_create([
    Author(name='Author 1', email='author1@example.com'),
    Author(name='Author 2', email='author2@example.com'),
    Author(name='Author 3', email='author3@example.com'),
])

# Create with relationships
category = Category.objects.create(name='Fiction', slug='fiction')
author = Author.objects.create(name='John Doe', email='john@example.com')

book = Book.objects.create(
    title='Python Guide',
    isbn='978-1234567890',
    author=author,
    category=category,
    price=29.99,
    publication_date='2024-01-15'
)
"""


# ============================================================
# READ OPERATIONS
# ============================================================

"""
# Get all objects
all_authors = Author.objects.all()
all_books = Book.objects.all()

# Get single object by ID
author = Author.objects.get(id=1)
book = Book.objects.get(pk=1)  # pk and id are the same

# Get single object by other fields
author = Author.objects.get(email='john@example.com')

# Get with related objects
book = Book.objects.select_related('author', 'category').get(id=1)

# Get or None (won't raise exception)
author = Author.objects.filter(id=100).first()  # Returns None if not found
book = Book.objects.filter(isbn='999').first()

# Get first object
first_author = Author.objects.first()
first_book = Book.objects.first()

# Get last object
last_author = Author.objects.last()
last_book = Book.objects.last()

# Get latest by field
latest_book = Book.objects.latest('created_at')
earliest_book = Book.objects.earliest('created_at')

# Count objects
total_authors = Author.objects.count()
total_books = Book.objects.count()
active_books = Book.objects.filter(is_active=True).count()

# Check if exists
if Author.objects.filter(email='john@example.com').exists():
    print("Author exists")

# Get objects in bulk by IDs
authors = Author.objects.filter(id__in=[1, 2, 3])

# Exclude objects
inactive_authors = Author.objects.exclude(is_active=True)

# Filter with conditions
active_authors = Author.objects.filter(is_active=True)
cheap_books = Book.objects.filter(price__lt=50)
recent_books = Book.objects.filter(publication_date__gte='2024-01-01')

# Iterate through results
for book in Book.objects.all():
    print(book.title)

# Convert to list
author_list = list(Author.objects.all())

# Get field values
author_names = Author.objects.values_list('name', flat=True)

# Get specific fields as dicts
books = Book.objects.values('title', 'price')
# [{'title': 'Python Guide', 'price': Decimal('29.99')}, ...]

# Get specific fields as tuples
books = Book.objects.values_list('title', 'author__name')
# [('Python Guide', 'John Doe'), ...]
"""


# ============================================================
# UPDATE OPERATIONS
# ============================================================

"""
# Update single object
book = Book.objects.get(id=1)
book.price = 34.99
book.save()

# Update single object - save specific fields only
book = Book.objects.get(id=1)
book.price = 34.99
book.save(update_fields=['price'])  # More efficient

# Update multiple objects with filter
Book.objects.filter(is_active=True).update(price=29.99)

# Update with conditions
Book.objects.filter(price__lt=30).update(price=30)

# Update with F expressions (update based on field value)
from django.db.models import F
Book.objects.update(price=F('price') * 1.1)  # Increase price by 10%

# Update multiple fields
Author.objects.filter(id=1).update(
    name='John Updated',
    bio='Updated biography'
)

# Update with related objects
Book.objects.filter(author__name='John Doe').update(price=25.00)

# Use update_or_create for conditional updates
author, created = Author.objects.update_or_create(
    email='john@example.com',
    defaults={
        'name': 'John Updated',
        'bio': 'Latest bio'
    }
)

# Bulk update (for performance with many objects)
books = list(Book.objects.filter(is_active=True))
for book in books:
    book.price *= 1.1  # Increase by 10%
Book.objects.bulk_update(books, ['price'])

# Defer and only (optimization techniques)
# Update only loaded fields (won't trigger full save)
books = Book.objects.only('price')
for book in books:
    book.price *= 1.1
    book.save()
"""


# ============================================================
# DELETE OPERATIONS
# ============================================================

"""
# Delete single object
author = Author.objects.get(id=1)
author.delete()

# Delete multiple objects with filter
Author.objects.filter(is_active=False).delete()

# Delete all objects (use with caution!)
# Author.objects.all().delete()

# Delete single with get_or_404 (will raise 404 if not found)
from django.shortcuts import get_object_or_404
author = get_object_or_404(Author, id=1)
author.delete()

# Check what will be deleted (CASCADE effects)
author = Author.objects.get(id=1)
# If CASCADE, this will also delete all related books
author.delete()

# Safe delete pattern (check before delete)
author = Author.objects.filter(id=1).first()
if author:
    author.delete()
    print("Deleted successfully")
else:
    print("Author not found")

# Delete with related_name
author = Author.objects.get(id=1)
author.books.all().delete()  # Delete all books by author
author.delete()

# Protect from deletion if related objects exist
# In model: on_delete=models.PROTECT
category = Category.objects.get(id=1)
try:
    category.delete()  # Will raise ProtectedError if books exist
except models.ProtectedError as e:
    print(f"Cannot delete: {e}")
"""


# ============================================================
# COMPLEX CRUD EXAMPLES
# ============================================================

"""
# Transaction example (all or nothing)
from django.db import transaction

try:
    with transaction.atomic():
        author = Author.objects.create(name='John', email='john@example.com')
        book = Book.objects.create(
            title='Python Guide',
            isbn='978-1234567890',
            author=author,
            price=29.99,
            publication_date='2024-01-15'
        )
except Exception as e:
    print(f"Transaction failed: {e}")

# Conditional create/update
email = 'john@example.com'
if Author.objects.filter(email=email).exists():
    Author.objects.filter(email=email).update(name='John Updated')
else:
    Author.objects.create(name='John New', email=email)

# Duplicate check before create
isbn = '978-1234567890'
if not Book.objects.filter(isbn=isbn).exists():
    book = Book.objects.create(
        title='New Book',
        isbn=isbn,
        author=author,
        price=29.99,
        publication_date='2024-01-15'
    )

# Batch create with transaction
authors_data = [
    {'name': 'Author 1', 'email': 'author1@example.com'},
    {'name': 'Author 2', 'email': 'author2@example.com'},
    {'name': 'Author 3', 'email': 'author3@example.com'},
]

with transaction.atomic():
    Author.objects.bulk_create([
        Author(**data) for data in authors_data
    ])

# Soft delete pattern (set is_active=False instead of deleting)
book = Book.objects.get(id=1)
book.is_active = False
book.save()

# Restore soft-deleted item
Book.objects.filter(id=1).update(is_active=True)

# Get only active items
active_books = Book.objects.filter(is_active=True)
"""


# ============================================================
# BEST PRACTICES
# ============================================================

"""
# 1. Use get_or_create for idempotent operations
author, created = Author.objects.get_or_create(
    email='john@example.com',
    defaults={'name': 'John Doe'}
)

# 2. Use select_related for ForeignKey/OneToOne
books = Book.objects.select_related('author').all()
for book in books:
    print(book.author.name)  # No extra queries

# 3. Use prefetch_related for ManyToMany/Reverse FK
# (Not in this example, but applicable)

# 4. Use only() and defer() for performance
books = Book.objects.only('title', 'price').all()

# 5. Use update() for bulk updates (faster than save())
Book.objects.filter(is_active=True).update(price=29.99)

# 6. Use bulk_create for many inserts
Author.objects.bulk_create([
    Author(name='Author {}'.format(i), email='author{}@example.com'.format(i))
    for i in range(100)
])

# 7. Check exists() before expensive operations
if Book.objects.filter(isbn='123').exists():
    book = Book.objects.get(isbn='123')

# 8. Use first() instead of get() when you're unsure
book = Book.objects.filter(id=1).first()
if book:
    print(book.title)

# 9. Be careful with delete() - it's permanent
# Consider soft delete or transactions

# 10. Use update_fields in save() for efficiency
book.save(update_fields=['price'])
"""

