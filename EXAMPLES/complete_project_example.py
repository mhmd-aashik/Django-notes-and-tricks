"""
Complete Django ORM Project Example

This is a complete, realistic example showing how to use Django ORM
in a real-world application - a Library Management System.
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


# ============================================================
# MODELS
# ============================================================


class Author(models.Model):
    """Author model"""

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Category(models.Model):
    """Book category"""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Publisher(models.Model):
    """Publisher model"""

    name = models.CharField(max_length=200, unique=True)
    email = models.EmailField()
    website = models.URLField()
    founded_year = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    """Book model with all relationships"""

    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    isbn13 = models.CharField(max_length=17, blank=True)

    # Relationships
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="books"
    )
    publisher = models.ForeignKey(
        Publisher, on_delete=models.SET_NULL, null=True, related_name="books"
    )

    # Book details
    description = models.TextField(blank=True)
    pages = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    language = models.CharField(max_length=50, default="English")

    # Metadata
    publication_date = models.DateField()
    edition = models.CharField(max_length=20, blank=True)
    is_available = models.BooleanField(default=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "title"]
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["author", "publication_date"]),
            models.Index(fields=["is_available"]),
        ]

    def __str__(self):
        return self.title

    def get_formatted_price(self):
        return f"${self.price:.2f}"


class Tag(models.Model):
    """Tag model for books"""

    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class BookTag(models.Model):
    """Through model for Book-Tag relationship"""

    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["book", "tag"]]

    def __str__(self):
        return f"{self.book.title} - {self.tag.name}"


class Review(models.Model):
    """Book reviews"""

    RATING_CHOICES = [
        (1, "1 - Poor"),
        (2, "2 - Fair"),
        (3, "3 - Good"),
        (4, "4 - Very Good"),
        (5, "5 - Excellent"),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")
    rating = models.IntegerField(
        choices=RATING_CHOICES, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [["book", "user"]]  # One review per user per book

    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.rating} stars)"


# ============================================================
# CUSTOM MANAGERS
# ============================================================


class AvailableBookManager(models.Manager):
    """Custom manager for available books"""

    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)


class BookQuerySet(models.QuerySet):
    """Custom QuerySet with chainable methods"""

    def available(self):
        return self.filter(is_available=True)

    def in_price_range(self, min_price, max_price):
        return self.filter(price__gte=min_price, price__lte=max_price)

    def recent(self, year):
        return self.filter(publication_date__year__gte=year)


class AdvancedBook(Book):
    """Proxy model with custom manager"""

    objects = models.Manager()  # Default
    available = AvailableBookManager()  # Custom

    class Meta:
        proxy = True

    @classmethod
    def get_by_query(cls):
        """Example using custom QuerySet"""
        return cls.objects.available().in_price_range(10, 50).recent(2020)


# ============================================================
# USAGE EXAMPLES
# ============================================================

"""
# Creating Data
# ==============

# Create authors
author1 = Author.objects.create(
    first_name='J.K.',
    last_name='Rowling',
    email='jk@example.com',
    bio='Author of Harry Potter series',
    country='UK'
)

author2 = Author.objects.create(
    first_name='Stephen',
    last_name='King',
    email='sking@example.com',
    bio='Master of horror',
    country='USA'
)

# Create categories
fiction = Category.objects.create(name='Fiction', slug='fiction')
fantasy = Category.objects.create(name='Fantasy', slug='fantasy', parent=fiction)
horror = Category.objects.create(name='Horror', slug='horror', parent=fiction)

# Create publishers
publisher = Publisher.objects.create(
    name='Bloomsbury Publishing',
    email='info@bloomsbury.com',
    website='https://bloomsbury.com',
    founded_year=1986
)

# Create books
book1 = Book.objects.create(
    title='Harry Potter and the Philosopher\'s Stone',
    isbn='9780747532699',
    author=author1,
    category=fantasy,
    publisher=publisher,
    pages=223,
    price=29.99,
    publication_date='1997-06-26'
)

book2 = Book.objects.create(
    title='The Shining',
    isbn='9780307743657',
    author=author2,
    category=horror,
    publisher=publisher,
    pages=447,
    price=19.99,
    publication_date='1977-01-28'
)

# Create tags
tag1 = Tag.objects.create(name='Magic', slug='magic')
tag2 = Tag.objects.create(name='Hogwarts', slug='hogwarts')
tag3 = Tag.objects.create(name='Thriller', slug='thriller')

# Add tags to books
book1.tags.add(tag1, tag2)
book2.tags.add(tag3)

# Create reviews
user = User.objects.create_user('reader1', 'reader1@example.com', 'password')
review = Review.objects.create(
    book=book1,
    user=user,
    rating=5,
    comment='Amazing book!',
    is_approved=True
)


# Querying Data
# ==============

# Basic queries
all_books = Book.objects.all()
available_books = Book.objects.filter(is_available=True)
cheap_books = Book.objects.filter(price__lt=30)

# Using select_related for performance
books_with_author = Book.objects.select_related('author', 'category').all()

# Using prefetch_related
books_with_tags = Book.objects.prefetch_related('tags').all()

# Complex query
recent_fiction_books = Book.objects.filter(
    category__name='Fiction',
    publication_date__year__gte=2020,
    is_available=True
).select_related('author').order_by('-publication_date')

# Aggregation
from django.db.models import Avg, Count, Sum

avg_price = Book.objects.aggregate(avg=Avg('price'))
books_per_author = Author.objects.annotate(book_count=Count('books'))

# Filtering with Q objects
from django.db.models import Q

books = Book.objects.filter(
    Q(author__last_name='Rowling') | Q(author__last_name='King'),
    Q(price__lt=50) | Q(is_available=True)
)


# Advanced Queries
# ================

# Books with average rating
from django.db.models import Avg, Count

books = Book.objects.annotate(
    avg_rating=Avg('reviews__rating'),
    review_count=Count('reviews')
).order_by('-avg_rating')

# Top-rated books
top_books = Book.objects.annotate(
    avg_rating=Avg('reviews__rating')
).filter(
    avg_rating__gte=4.0,
    review_count__gte=5
).order_by('-avg_rating')[:10]

# Authors with most books
top_authors = Author.objects.annotate(
    book_count=Count('books')
).order_by('-book_count')[:10]

# Recent books by category
from django.db.models import Count, Max

category_stats = Category.objects.annotate(
    book_count=Count('books'),
    latest_book_date=Max('books__publication_date')
)

# Using F expressions
from django.db.models import F

# Increase all prices by 10%
Book.objects.update(price=F('price') * 1.1)

# Books where cost > price
# (if we had a cost field)
# expensive = Book.objects.filter(cost__gt=F('price'))


# Transactions
# ==============

from django.db import transaction

@transaction.atomic
def transfer_book(book_id, from_category, to_category):
    book = Book.objects.select_for_update().get(id=book_id)
    old_category = book.category
    book.category = to_category
    book.save()
    # Both operations succeed or both fail


# Performance Optimization
# ========================

def get_book_list():
    # Optimized query
    return Book.objects.select_related(
        'author',
        'category',
        'publisher'
    ).prefetch_related(
        'tags',
        'reviews'
    ).filter(
        is_available=True
    ).order_by('-created_at')


# Dashboard Statistics
# ====================

def get_dashboard_stats():
    from django.db.models import Avg, Count, Sum
    
    return {
        'total_books': Book.objects.count(),
        'available_books': Book.objects.filter(is_available=True).count(),
        'total_authors': Author.objects.count(),
        'total_categories': Category.objects.count(),
        'avg_price': Book.objects.aggregate(avg=Avg('price'))['avg'],
        'total_value': Book.objects.aggregate(total=Sum('price'))['total'],
        'books_this_year': Book.objects.filter(
            publication_date__year=2024
        ).count(),
        'avg_rating': Review.objects.aggregate(
            avg=Avg('rating')
        )['avg'],
    }
"""


# ============================================================
# VIEW EXAMPLES (for views.py)
# ============================================================

"""
from django.shortcuts import render
from django.views.generic import ListView, DetailView
from django.db.models import Prefetch, Avg, Count

class BookListView(ListView):
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    
    def get_queryset(self):
        return Book.objects.select_related(
            'author', 'category', 'publisher'
        ).prefetch_related(
            'tags'
        ).annotate(
            avg_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        ).order_by('-created_at')


class BookDetailView(DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    
    def get_queryset(self):
        return Book.objects.select_related(
            'author', 'category', 'publisher'
        ).prefetch_related(
            'tags',
            Prefetch(
                'reviews',
                queryset=Review.objects.filter(is_approved=True)
            )
        ).annotate(
            avg_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        )
"""
