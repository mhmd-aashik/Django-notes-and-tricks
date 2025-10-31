"""
Performance Optimization Examples

Demonstrates select_related, prefetch_related, and other optimization techniques.
"""

from django.db import models


# Sample Models
class Author(models.Model):
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    email = models.EmailField()
    
    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # ForeignKeys
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='books')
    
    # ManyToMany
    tags = models.ManyToManyField(Tag, related_name='books')
    
    def __str__(self):
        return self.title


# ============================================================
# SELECT_RELATED (ForeignKey, OneToOne)
# ============================================================

"""
# WITHOUT select_related - N+1 Query Problem
# 1 query for books + N queries for authors = N+1 queries
books = Book.objects.all()
for book in books:
    print(book.author.name)  # Extra query for each book!
    print(book.category.name if book.category else 'No category')  # Extra query!

# Result: If 100 books = 1 + 100 = 101 queries!

# WITH select_related - 1 Query
# 1 query with JOIN = 1 query total
books = Book.objects.select_related('author', 'category').all()
for book in books:
    print(book.author.name)  # No extra query!
    print(book.category.name if book.category else 'No category')  # No extra query!

# Result: If 100 books = 1 query!

# select_related with chained relationships
# If Author has a ForeignKey to Country
books = Book.objects.select_related('author__country').all()

# Multiple levels
books = Book.objects.select_related('author', 'author__country').all()
"""


# ============================================================
# PREFETCH_RELATED (ManyToMany, Reverse ForeignKey)
# ============================================================

"""
# WITHOUT prefetch_related - N+1 Query Problem
# 1 query for books + N queries for tags = N+1 queries
books = Book.objects.all()
for book in books:
    print(book.tags.all())  # Extra query for each book!
    print(book.author.name)  # This needs select_related

# Result: If 100 books = 1 + 100 = 101 queries!

# WITH prefetch_related - 2 Queries
# 1 query for books + 1 query for all tags = 2 queries
books = Book.objects.prefetch_related('tags').all()
for book in books:
    print(book.tags.all())  # No extra query!

# Result: If 100 books = 2 queries!

# prefetch_related for reverse ForeignKey
authors = Author.objects.prefetch_related('books').all()
for author in authors:
    print(author.books.all())  # No extra query!
"""


# ============================================================
# COMBINING SELECT_RELATED AND PREFETCH_RELATED
# ============================================================

"""
# Both ForeignKey and ManyToMany
books = Book.objects.select_related(
    'author',  # ForeignKey
    'category'  # ForeignKey
).prefetch_related(
    'tags'  # ManyToMany
).all()

for book in books:
    print(book.author.name)  # From select_related
    print(book.category.name)  # From select_related
    print(book.tags.all())  # From prefetch_related

# Result: 1 query for books/authors/categories + 1 query for tags = 2 queries!

# Chained prefetch_related
# If Tag has a ManyToMany to Topic
books = Book.objects.prefetch_related(
    'tags',
    'tags__topics'
).all()

# Nested prefetch
# Get books with tags and reviews
books = Book.objects.select_related(
    'author'
).prefetch_related(
    'tags',
    'reviews'
).all()
"""


# ============================================================
# PREFETCH_OBJECT FOR CUSTOM QUERIES
# ============================================================

"""
# Prefetch only specific related objects
from django.db.models import Prefetch

active_tags = Tag.objects.filter(is_active=True)
books = Book.objects.prefetch_related(
    Prefetch('tags', queryset=active_tags, to_attr='active_tags_list')
).all()

for book in books:
    print(book.active_tags_list)  # Only active tags

# Prefetch with additional annotations
reviewed_books = Book.objects.prefetch_related(
    Prefetch(
        'reviews',
        queryset=Review.objects.filter(is_approved=True)
            .annotate(rating_double=F('rating') * 2),
        to_attr='approved_reviews'
    )
).all()
"""


# ============================================================
# ONLY() AND DEFER() OPTIMIZATION
# ============================================================

"""
# Only load specific fields
books = Book.objects.only('title', 'price').all()

# Defer loading of heavy fields
books = Book.objects.defer('description', 'full_text').all()

# Combined with select_related
books = Book.objects.select_related('author').only(
    'title', 'price', 'author__name'
).all()

# When to use:
# - Text fields (description, content)
# - Binary fields (images, files)
# - Large JSONField
"""


# ============================================================
# VALUES() AND VALUES_LIST() OPTIMIZATION
# ============================================================

"""
# Get only specific fields as dictionaries
titles_and_prices = Book.objects.values('title', 'price')

# Much more efficient than loading full objects
for item in titles_and_prices:
    print(item['title'], item['price'])

# Values list (even more efficient)
titles = Book.objects.values_list('title', flat=True)
# Returns ['Book 1', 'Book 2', ...]

# With related fields
books_data = Book.objects.select_related('author').values(
    'title', 'price', 'author__name'
)

# Named tuples
books = Book.objects.values_list('title', 'price', named=True)
for book in books:
    print(book.title, book.price)
"""


# ============================================================
# EXISTS() OPTIMIZATION
# ============================================================

"""
# Instead of loading and counting
if Book.objects.filter(is_active=True).count() > 0:  # Loads all
    pass

# Use exists() - stops after finding one
if Book.objects.filter(is_active=True).exists():  # Stops early
    pass

# Much more efficient!
"""


# ============================================================
# ITERATOR() FOR LARGE QUERYSETS
# ============================================================

"""
# Process large querysets efficiently
# iterator() doesn't cache results
for book in Book.objects.iterator(chunk_size=1000):
    process_book(book)

# Use when:
# - Processing thousands/millions of objects
# - Memory is limited
# - One-time processing

# Don't use when:
# - Need to iterate multiple times
# - Need to access with [:]
# - Small querysets (< 1000 objects)
"""


# ============================================================
# AGGREGATION OPTIMIZATION
# ============================================================

"""
from django.db.models import Count, Avg, Sum

# Instead of loading all objects
books = Book.objects.all()
total = sum(book.price for book in books)  # Bad!

# Use aggregation - 1 query
total = Book.objects.aggregate(total=Sum('price'))['total']  # Good!

# Count in database, not Python
count = len(Book.objects.all())  # Loads all objects
count = Book.objects.count()  # Database count - better!
"""


# ============================================================
# DATABASE INDEXING
# ============================================================

"""
# Add indexes to frequently queried fields
class Book(models.Model):
    title = models.CharField(max_length=200, db_index=True)  # Single field
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL)
    
    class Meta:
        indexes = [
            models.Index(fields=['author', 'category']),  # Composite
            models.Index(fields=['-created_at']),  # Descending
        ]
"""


# ============================================================
# REAL-WORLD EXAMPLE
# ============================================================

"""
# Scenario: Display list of books with author and tags
# WITHOUT optimization
def book_list_view():
    books = Book.objects.all()  # 1 query
    results = []
    for book in books:  # N queries for authors, N queries for tags
        results.append({
            'title': book.title,
            'author': book.author.name,  # Extra query!
            'tags': [tag.name for tag in book.tags.all()],  # Extra query!
        })
    # Total: 1 + N + N = 2N+1 queries (e.g., 201 queries for 100 books)

# WITH optimization
def book_list_view_optimized():
    books = Book.objects.select_related(
        'author', 'category'
    ).prefetch_related(
        'tags'
    ).all()  # 2 queries total
    results = []
    for book in books:  # No extra queries!
        results.append({
            'title': book.title,
            'author': book.author.name,
            'tags': [tag.name for tag in book.tags.all()],
        })
    # Total: 2 queries for any number of books!

# Even better with values()
def book_list_view_best():
    books = Book.objects.select_related('author').values(
        'title', 'author__name'
    ).prefetch_related('tags').all()
    # Only loads needed fields
"""


# ============================================================
# TIPS AND TRICKS
# ============================================================

"""
# 1. Use django-debug-toolbar to identify N+1 queries
# python manage.py shell_plus --print-sql

# 2. Check query count
from django.db import connection
print(len(connection.queries))

# 3. Use explain() to see query plan
Book.objects.filter(title__icontains='python').explain()

# 4. Test with realistic data sizes
# Performance varies significantly with data volume

# 5. Consider pagination for large lists
from django.core.paginator import Paginator

paginator = Paginator(Book.objects.all(), 25)
page = paginator.get_page(1)

# 6. Cache expensive queries
from django.core.cache import cache

def get_popular_books():
    cache_key = 'popular_books'
    books = cache.get(cache_key)
    if not books:
        books = Book.objects.select_related('author').prefetch_related('tags')[:10]
        cache.set(cache_key, books, 300)  # 5 minutes
    return books

# 7. Use raw() sparingly and carefully
books = Book.objects.raw('SELECT * FROM books WHERE price > %s', [50])

# 8. Monitor slow queries
# Enable query logging in settings
LOGGING = {
    'loggers': {
        'django.db.backends': {
            'level': 'DEBUG',
        },
    },
}
"""

