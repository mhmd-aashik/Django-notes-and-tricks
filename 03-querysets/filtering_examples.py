"""
Complete Filtering and Query Examples

Demonstrates all filtering capabilities in Django ORM.
"""

from django.db import models
from django.db.models import Q
from django.utils import timezone


# Sample Models
class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    age = models.IntegerField()
    country = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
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
    pages = models.IntegerField()
    publication_date = models.DateField()
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.title


# ============================================================
# BASIC FILTERING
# ============================================================

"""
# Filter by single field
active_books = Book.objects.filter(is_active=True)
johns_books = Book.objects.filter(author__name='John Doe')

# Filter by multiple fields (AND)
books = Book.objects.filter(is_active=True, price__lt=50)

# Chain filters (AND)
books = Book.objects.filter(is_active=True).filter(price__lt=50)

# Exclude objects
inactive_books = Book.objects.exclude(is_active=True)
expensive_books = Book.objects.exclude(price__lt=100)

# Combine filter and exclude
cheap_books = Book.objects.filter(is_active=True).exclude(price__gt=50)
"""


# ============================================================
# COMPARISON LOOKUPS
# ============================================================

"""
# Greater than
books = Book.objects.filter(price__gt=50)
authors = Author.objects.filter(age__gt=40)

# Greater than or equal
books = Book.objects.filter(price__gte=50)
authors = Author.objects.filter(age__gte=40)

# Less than
books = Book.objects.filter(price__lt=50)
authors = Author.objects.filter(age__lt=40)

# Less than or equal
books = Book.objects.filter(price__lte=50)
authors = Author.objects.filter(age__lte=40)

# Exact match
books = Book.objects.filter(title__exact='Python Guide')

# Not equal
books = Book.objects.exclude(title='Python Guide')
"""


# ============================================================
# TEXT LOOKUPS
# ============================================================

"""
# Contains (case-sensitive)
books = Book.objects.filter(title__contains='Python')

# Contains (case-insensitive)
books = Book.objects.filter(title__icontains='python')

# Starts with
books = Book.objects.filter(title__startswith='Python')
books = Book.objects.filter(title__istartswith='python')  # Case-insensitive

# Ends with
books = Book.objects.filter(title__endswith='Guide')
books = Book.objects.filter(title__iendswith='guide')  # Case-insensitive

# Regular expression (case-sensitive)
books = Book.objects.filter(title__regex=r'^[A-Z]')  # Starts with uppercase

# Regular expression (case-insensitive)
books = Book.objects.filter(title__iregex=r'^python')

# Is empty (for CharField/TextField)
books = Book.objects.filter(description__isnull=True)
books = Book.objects.filter(description='')

# Not empty
books = Book.objects.exclude(description='')
books = Book.objects.filter(description__isnull=False)
"""


# ============================================================
# DATE/ window LOOKUPS
# ============================================================

"""
from datetime import date, timedelta

# Year
books = Book.objects.filter(publication_date__year=2024)
books = Book.objects.filter(publication_date__year__gte=2020)

# Month (1-12)
books = Book.objects.filter(publication_date__month=1)
books = Book.objects.filter(publication_date__month__in=[1, 2, 3])

# Day
books = Book.objects.filter(publication_date__day=15)

# Week (1-52)
books = Book.objects.filter(publication_date__week=20)

# Week day (0=Sunday, 6=Saturday)
books = Book.objects.filter(publication_date__week_day=2)  # Monday

# Date range
start_date = date(2024, 1, 1)
end_date = date(2024, 12, 31)
books = Book.objects.filter(publication_date__gte=start_date)
books = Book.objects.filter(publication_date__lte=end_date)
books = Book.objects.filter(
    publication_date__gte=start_date,
    publication_date__lte=end_date
)

# Last 30 days
today = date.today()
books = Book.objects.filter(
    publication_date__gte=today - timedelta(days=30)
)

# This year
books = Book.objects.filter(publication_date__year=date.today().year)

# DateTime lookups
authors = Author.objects.filter(created_at__date__gte=date(2024, 1, 1))
authors = Author.objects.filter(created_at__hour=12)  # 12:00-12:59
authors = Author.objects.filter(created_at__minute=30)  # :30 minutes
"""


# ============================================================
# IN/EXISTS LOOKUPS
# ============================================================

"""
# In (list or QuerySet)
books = Book.objects.filter(author__name__in=['John Doe', 'Jane Smith'])
books = Book.objects.filter(price__in=[19.99, 29.99, 39.99])

# Not in
books = Book.objects.exclude(author__name__in=['John Doe', 'Jane Smith'])

# In with QuerySet
active_authors = Author.objects.filter(is_active=True)
books = Book.objects.filter(author__in=active_authors)
"""
# Exists
books_with_author = Book.objects.filter(author__isnull=False)
books_with_description = Book.objects.exclude(description='')


# ============================================================
# NULL LOOKUPS
# ============================================================

"""
# Is null
books = Book.objects.filter(category__isnull=True)
books = Book.objects.filter(description__isnull=True)

# Is not null
books = Book.objects.filter(category__isnull=False)
books = Book.objects.filter(description__isnull=False)

# Null with text field
books = Book.objects.filter(description='')  # Empty string
books = Book.objects.filter(description__isnull=True)  # NULL value
"""


# ============================================================
# Q OBJECTS (COMPLEX QUERIES)
# ============================================================

"""
# OR condition
books = Book.objects.filter(
    Q(author__name='John Doe') | Q(author__name='Jane Smith')
)

# AND condition
books = Book.objects.filter(
    Q(is_active=True) & Q(price__lt=50)
)

# NOT condition
books = Book.objects.filter(~Q(author__name='John Doe'))
books = Book.objects.exclude(author__name='John Doe')  # Same as above

# Complex combinations
books = Book.objects.filter(
    Q(author__name='John Doe') | Q(author__name='Jane Smith'),
    Q(price__lt=50) | Q(is_active=True)
)

# Nested Q objects
books = Book.objects.filter(
    Q(
        Q(author__name='John Doe') | Q(author__name='Jane Smith')
    ) & Q(price__lt=50)
)

# Combining Q with regular filters
books = Book.objects.filter(
    is_active=True
).filter(
    Q(price__lt=30) | Q(author__age__lt=40)
)

# Q with in
books = Book.objects.filter(
    Q(author__name__in=['John Doe', 'Jane Smith']) | Q(is_active=True)
)

# Q with contains
books = Book.objects.filter(
    Q(title__icontains='python') | Q(title__icontains='django')
)
"""


# ============================================================
# RELATED FIELD LOOKUPS
# ============================================================

"""
# Single level relationship
books = Book.objects.filter(author__name='John Doe')
books = Book.objects.filter(author__country='USA')

# Multiple levels
# (if Author had a ForeignKey to Country model)
# books = Book.objects.filter(author__country__name='USA')

# Reverse relationship
authors = Author.objects.filter(books__is_active=True).distinct()
authors = Author.objects.filter(books__price__lt=50).distinct()

# With multiple conditions
authors = Author.objects.filter(
    books__is_active=True,
    books__price__lt=50
).distinct()

# Chained lookups
cheap_books_by_old_authors = Book.objects.filter(
    author__age__gt=60,
    price__lt=30
)

# is_null on related fields
books_with_category = Book.objects.filter(category__isnull=False)
books_without_category = Book.objects.filter(category__isnull=True)

# Related field exists
authors_with_books = Author.objects.filter(books__isnull=False).distinct()
authors_without_books = Author.objects.filter(books__isnull=True)
"""


# ============================================================
# ORDERING
# ============================================================

"""
# Single field
books = Book.objects.order_by('title')
books = Book.objects.order_by('-price')  # Descending

# Multiple fields
books = Book.objects.order_by('author__name', '-price')

# Case-insensitive
books = Book.objects.order_by('title__lower')

# Random order
books = Book.objects.order_by('?')

# Default ordering in model
class Book(models.Model):
    # ...
    class Meta:
        ordering = ['title']  # Applied by default

# Override default ordering
books = Book.objects.order_by('-publication_date')
books = Book.objects.order_by()  # Remove ordering
"""


# ============================================================
# SLICING AND LIMITING
# ============================================================

"""
# First N records
books = Book.objects.all()[:5]
books = Book.objects.filter(is_active=True)[:10]

# Skip first N
books = Book.objects.all()[5:]

# Range
books = Book.objects.all()[5:15]

# Methods
first_book = Book.objects.first()
last_book = Book.objects.last()
latest_book = Book.objects.latest('publication_date')
earliest_book = Book.objects.earliest('publication_date')
"""


# ============================================================
# DISTINCT
# ============================================================

"""
# Remove duplicates
authors = Author.objects.filter(books__is_active=True).distinct()

# Count distinct
distinct_count = Author.objects.filter(
    books__is_active=True
).distinct().count()
"""


# ============================================================
# VALUES AND VALUES_LIST
# ============================================================

"""
# Get specific fields as dictionaries
books = Book.objects.values('title', 'price')
# [{'title': 'Python Guide', 'price': Decimal('29.99')}, ...]

# Include related fields
books = Book.objects.values('title', 'author__name')
# [{'title': 'Python Guide', 'author__name': 'John Doe'}, ...]

# Values list (returns tuples)
titles = Book.objects.values_list('title', flat=True)
# ['Python Guide', 'Django Tutorial', ...]

titles_and_prices = Book.objects.values_list('title', 'price')
# [('Python Guide', Decimal('29.99')), ...]

# Named values_list (returns named tuples)
books = Book.objects.values_list('title', 'price', named=True)
for book in books:
    print(book.title, book.price)
"""


# ============================================================
# COMBINING TECHNIQUES
# ============================================================

"""
# Complete query example
recent_cheap_python_books = Book.objects.filter(
    title__icontains='python',
    price__lt=50,
    publication_date__gte=date(2024, 1, 1),
    is_active=True
).select_related('author').order_by('-publication_date')[:10]

# Active authors with books published this year
active_authors_with_recent_books = Author.objects.filter(
    is_active=True,
    books__publication_date__year=2024
).distinct().order_by('name')

# Complex Q example
books = Book.objects.filter(
    Q(
        Q(author__name__icontains='john') | Q(title__icontains='python')
    ) & Q(
        Q(price__lt=50) | Q(is_active=True)
    ) & ~Q(
        category__name='Archived'
    )
).select_related('author', 'category')
"""

