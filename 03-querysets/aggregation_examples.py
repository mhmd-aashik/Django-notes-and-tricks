"""
Aggregation Examples

Demonstrates aggregate functions and grouping in Django ORM.
"""

from django.db import models
from django.db.models import Avg, Count, Max, Min, Sum, StdDev, Variance
from django.utils import timezone


# Sample Models
class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    age = models.IntegerField()
    country = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    pages = models.IntegerField()
    publication_date = models.DateField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title


class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField()  # 1-5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.book.title} - {self.rating} stars"


# ============================================================
# BASIC AGGREGATION
# ============================================================

"""
# Count - Total number of records
total_books = Book.objects.count()
total_authors = Author.objects.count()

# Using aggregate
stats = Book.objects.aggregate(count=Count('id'))
# {'count': 100}

# Average
avg_price = Book.objects.aggregate(avg=Avg('price'))
avg_pages = Book.objects.aggregate(avg=Avg('pages'))

# Maximum
max_price = Book.objects.aggregate(max=Max('price'))
max_pages = Book.objects.aggregate(max=Max('pages'))
newest_book = Book.objects.aggregate(newest=Max('publication_date'))

# Minimum
min_price = Book.objects.aggregate(min=Min('price'))
min_pages = Book.objects.aggregate(min=Min('pages'))
oldest_book = Book.objects.aggregate(oldest=Min('publication_date'))

# Sum
total_value = Book.objects.aggregate(total=Sum('price'))
total_pages = Book.objects.aggregate(total=Sum('pages'))

# Multiple aggregations at once
stats = Book.objects.aggregate(
    count=Count('id'),
    avg_price=Avg('price'),
    max_price=Max('price'),
    min_price=Min('price'),
    total_value=Sum('price'),
    avg_pages=Avg('pages')
)
# {
#   'count': 100,
#   'avg_price': Decimal('29.99'),
#   'max_price': Decimal('99.99'),
#   'min_price': Decimal('9.99'),
#   'total_value': Decimal('2999.00'),
#   'avg_pages': Decimal('350.00')
# }

# Standard Deviation
price_stddev = Book.objects.aggregate(stddev=StdDev('price'))

# Variance
price_variance = Book.objects.aggregate(variance=Variance('price'))

# Combining aggregation with filtering
active_books_stats = Book.objects.filter(is_active=True).aggregate(
    count=Count('id'),
    avg_price=Avg('price')
)

cheap_books_stats = Book.objects.filter(price__lt=50).aggregate(
    count=Count('id'),
    total_value=Sum('price')
)
"""


# ============================================================
# AGGREGATION WITH ANNOTATION
# ============================================================

"""
# Annotate each object with related count
authors = Author.objects.annotate(book_count=Count('books'))
for author in authors:
    print(f"{author.name}: {author.book_count} books")

# Filter annotated queryset
authors_with_many_books = Author.objects.annotate(
    book_count=Count('books')
).filter(book_count__gt=5)

# Annotate with average of related objects
books = Book.objects.annotate(
    avg_rating=Avg('reviews__rating')
)
for book in books:
    print(f"{book.title}: {book.avg_rating}")

# Annotate with multiple aggregations
authors = Author.objects.annotate(
    book_count=Count('books'),
    avg_price=Avg('books__price'),
    total_value=Sum('books__price')
)

# Conditional aggregation
# Count books by active status
books = Book.objects.annotate(
    active_book_count=Count(
        models.Case(
            models.When(is_active=True, then=1),
            output_field=models.IntegerField()
        )
    )
)

# Count with distinct
authors = Author.objects.annotate(
    unique_books=Count('books', distinct=True)
)
"""


# ============================================================
# GROUPING WITH VALUES/ANNOTATE
# ============================================================

"""
# Group by field and aggregate
# Books per author
author_stats = Author.objects.values('name').annotate(
    book_count=Count('books'),
    avg_price=Avg('books__price')
)

# Books per year
yearly_stats = Book.objects.values('publication_date__year').annotate(
    book_count=Count('id'),
    total_value=Sum('price')
)

# Books per author per year
author_year_stats = Book.objects.values(
    'author__name',
    'publication_date__year'
).annotate(
    book_count=Count('id')
)

# Top N by count
top_authors = Author.objects.annotate(
    book_count=Count('books')
).order_by('-book_count')[:5]

# Categories by average price
from django.db.models import F
category_stats = Book.objects.values('category').annotate(
    book_count=Count('id'),
    avg_price=Avg('price')
).order_by('-avg_price')
"""


# ============================================================
# AGGREGATION WITH RELATED FIELDS
# ============================================================

"""
# Total reviews per book
books = Book.objects.annotate(
    review_count=Count('reviews')
)

# Average rating per book
books = Book.objects.annotate(
    avg_rating=Avg('reviews__rating')
)

# Authors with most reviews across all their books
authors = Author.objects.annotate(
    total_reviews=Count('books__reviews')
).order_by('-total_reviews')

# Books with highest average rating
top_rated_books = Book.objects.annotate(
    avg_rating=Avg('reviews__rating')
).order_by('-avg_rating')[:10]

# Authors with best average book rating
authors = Author.objects.annotate(
    avg_book_rating=Avg('books__reviews__rating')
).order_by('-avg_book_rating')
"""


# ============================================================
# ADVANCED AGGREGATION
# ============================================================

"""
# Conditional aggregation with Case/When
from django.db.models import Case, When, IntegerField

# Count expensive books per author
authors = Author.objects.annotate(
    expensive_books=Count(
        Case(
            When(books__price__gt=50, then=1),
            output_field=IntegerField()
        )
    )
)

# Calculate percentage
total_books = Book.objects.count()
authors = Author.objects.annotate(
    book_count=Count('books')
).annotate(
    percentage=models.F('book_count') * 100.0 / total_books
)

# Filter on aggregation
# Only authors with more than 5 books
authors = Author.objects.annotate(
    book_count=Count('books')
).filter(book_count__gt=5)

# HAVING clause equivalent
from django.db.models import Q
authors_with_high_prices = Author.objects.annotate(
    avg_price=Avg('books__price')
).filter(avg_price__gt=50)

# Multiple annotations with different filters
authors = Author.objects.annotate(
    cheap_books=Count(
        Case(When(books__price__lt=30, then=1), output_field=IntegerField())
    ),
    expensive_books=Count(
        Case(When(books__price__gt=50, then=1), output_field=IntegerField())
    )
)
"""


# ============================================================
# AGGREGATION PATTERNS
# ============================================================

"""
# Dashboard statistics
stats = {
    'total_books': Book.objects.count(),
    'total_authors': Author.objects.count(),
    'avg_price': Book.objects.aggregate(avg=Avg('price'))['avg'],
    'total_value': Book.objects.aggregate(total=Sum('price'))['total'],
    'active_books': Book.objects.filter(is_active=True).count(),
    'books_this_year': Book.objects.filter(
        publication_date__year=2024
    ).count()
}

# Top performers
top_authors = Author.objects.annotate(
    book_count=Count('books'),
    avg_rating=Avg('books__reviews__rating'),
    total_reviews=Count('books__reviews')
).filter(
    book_count__gte=3
).order_by('-avg_rating')[:10]

# Trend analysis
# Books published per month this year
monthly_stats = Book.objects.filter(
    publication_date__year=2024
).values('publication_date__month').annotate(
    count=Count('id')
).order_by('publication_date__month')

# Sales analysis by category
category_stats = Book.objects.values('category__name').annotate(
    book_count=Count('id'),
    avg_price=Avg('price'),
    total_value=Sum('price')
).order_by('-total_value')

# Author performance
author_performance = Author.objects.annotate(
    books_published=Count('books'),
    avg_book_price=Avg('books__price'),
    avg_rating=Avg('books__reviews__rating'),
    total_reviews=Count('books__reviews')
).filter(
    is_active=True
).order_by('-avg_rating')

# Price distribution
price_ranges = Book.objects.extra(
    select={
        'price_range': '''
            CASE
                WHEN price < 20 THEN 'Under $20'
                WHEN price < 50 THEN '$20-$50'
                WHEN price < 100 THEN '$50-$100'
                ELSE 'Over $100'
            END
        '''
    }
).values('price_range').annotate(
    count=Count('id')
)
"""


# ============================================================
# SUBQUERY AGGREGATION
# ============================================================

"""
from django.db.models import OuterRef, Subquery

# Books with author's total book count
author_book_count = Book.objects.filter(
    author=OuterRef('author')
).aggregate(count=Count('id'))['count']

books = Book.objects.annotate(
    author_total_books=Subquery(
        Book.objects.filter(
            author=OuterRef('author')
        ).values('author').annotate(count=Count('id'))
    )
)

# Simpler approach
books = Book.objects.annotate(
    author_total_books=Count('author__books')
)
"""


# ============================================================
# BEST PRACTICES
# ============================================================

"""
# 1. Use select_related/prefetch_related before aggregation
authors = Author.objects.select_related('country').annotate(
    book_count=Count('books')
)

# 2. Use values() for grouping when needed
stats = Book.objects.values('author__country').annotate(
    count=Count('id')
)

# 3. Filter before annotating when possible (more efficient)
authors = Author.objects.filter(
    is_active=True
).annotate(
    book_count=Count('books')
)

# 4. Use distinct() for ManyToMany aggregations
authors = Author.objects.annotate(
    unique_tags=Count('books__tags', distinct=True)
)

# 5. Cache aggregated values if used multiple times
stats = Book.objects.aggregate(
    avg=Avg('price'),
    max=Max('price'),
    min=Min('price')
)
"""

