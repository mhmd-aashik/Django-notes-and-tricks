"""
Complete Django Models Example
This file demonstrates all common field types and options
"""

from django.db import models  # pyright: ignore[reportMissingImports]
from django.core.validators import (  # pyright: ignore[reportMissingImports]
    MinValueValidator,
    MaxValueValidator,
)  # pyright: ignore[reportMissingImports]
from django.urls import reverse  # pyright: ignore[reportMissingImports]


class Author(models.Model):
    """Author model with various field types"""

    # String fields
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True, help_text="Contact email")
    bio = models.TextField(blank=True, help_text="Biography")
    website = models.URLField(blank=True)
    slug = models.SlugField(unique=True, help_text="URL-friendly name")

    # Boolean fields
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)

    # Date fields
    birth_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # File fields (requires Pillow for ImageField)
    photo = models.ImageField(upload_to="authors/", blank=True, null=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "Author"
        verbose_name_plural = "Authors"
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):

        return reverse("author_detail", kwargs={"slug": self.slug})


class Category(models.Model):
    """Book categories"""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Book(models.Model):
    """Book model with relationships and various fields"""

    # Status choices
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("out_of_print", "Out of Print"),
    ]

    # Rating choices
    RATING_CHOICES = [
        (1, "Poor"),
        (2, "Fair"),
        (3, "Good"),
        (4, "Very Good"),
        (5, "Excellent"),
    ]

    # Basic fields
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    isbn = models.CharField(max_length=13, unique=True, help_text="13-character ISBN")

    # Text fields
    description = models.TextField(help_text="Book description")
    excerpt = models.TextField(max_length=500, blank=True, help_text="Short excerpt")

    # Relationships
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="books",
        help_text="Primary author",
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="books"
    )

    # Numeric fields
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    pages = models.PositiveIntegerField(help_text="Number of pages")
    stock_quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    rating = models.IntegerField(choices=RATING_CHOICES, default=3)

    # Boolean fields
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)

    # Date fields
    publication_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # File fields
    cover_image = models.ImageField(upload_to="book_covers/", blank=True, null=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")

    class Meta:
        ordering = ["-created_at", "title"]
        verbose_name = "Book"
        verbose_name_plural = "Books"
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["author", "publication_date"]),
            models.Index(fields=["status"]),
        ]
        unique_together = [["title", "author"]]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("book_detail", kwargs={"slug": self.slug})

    def get_formatted_price(self):
        """Return formatted price"""
        return f"${self.price:.2f}"

    def in_stock(self):
        """Check if book is in stock"""
        return self.stock_quantity > 0

    def available_for_sale(self):
        """Check if book can be sold"""
        return self.is_active and self.status == "published" and self.in_stock()

    def days_since_publication(self):
        """Calculate days since publication"""
        from datetime import date

        return (date.today() - self.publication_date).days

    def is_new(self):
        """Check if book was added recently"""
        from datetime import date, timedelta

        created_date = self.created_at.date()
        return created_date > date.today() - timedelta(days=30)


class Tag(models.Model):
    """Tags for books"""

    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class BookTag(models.Model):
    """Many-to-Many relationship between Book and Tag (with extra fields)"""

    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["book", "tag"]]
        ordering = ["-created_at"]


class Review(models.Model):
    """Book reviews"""

    RATING_CHOICES = [
        (1, "★"),
        (2, "★★"),
        (3, "★★★"),
        (4, "★★★★"),
        (5, "★★★★★"),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
    reviewer_name = models.CharField(max_length=100)
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    is_verified_purchase = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Review"
        verbose_name_plural = "Reviews"

    def __str__(self):
        return f"{self.book.title} - {self.rating} stars"


# Example of using abstract base classes
class TimestampModel(models.Model):
    """Abstract base class with timestamp fields"""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class BaseModel(models.Model):
    """Abstract base class with common fields"""

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class BlogPost(BaseModel):
    """Example of inheriting from abstract base class"""

    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(Author, on_delete=models.CASCADE)

    # Inherits: is_active, created_at, updated_at

    def __str__(self):
        return self.title


# Custom Manager Example
class PublishedBookManager(models.Manager):
    """Custom manager for published books"""

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True, status="published")


class FeaturedBookManager(models.Manager):
    """Custom manager for featured books"""

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(is_active=True, is_featured=True, status="published")
        )


class AdvancedBook(Book):
    """Example of using custom managers"""

    # Add the same fields as Book but with custom managers

    class Meta:
        proxy = True  # Don't create new table

    # Custom managers
    objects = models.Manager()  # Default manager
    published = PublishedBookManager()  # Custom manager
    featured = FeaturedBookManager()  # Custom manager


# Usage Examples in code:
"""
# Creating instances
author = Author.objects.create(
    first_name='John',
    last_name='Doe',
    email='john@example.com',
    slug='john-doe'
)

book = Book.objects.create(
    title='Django for Beginners',
    slug='django-for-beginners',
    isbn='978-1234567890',
    description='A comprehensive guide to Django',
    author=author,
    price=29.99,
    pages=350,
    publication_date='2024-01-15',
    rating=5
)

# Using custom managers
published_books = AdvancedBook.published.all()
featured_books = AdvancedBook.featured.all()

# Using model methods
print(book.get_formatted_price())  # "$29.99"
print(book.in_stock())  # True/False
print(book.is_new())  # True/False
"""
