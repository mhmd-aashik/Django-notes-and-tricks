"""
Many-to-One (ForeignKey) Relationship Examples

A Many-to-One relationship means many records in one table
can relate to ONE record in another table.

Also known as ForeignKey in Django.
"""

from django.db import models
from django.contrib.auth.models import User


# Example 1: Basic Many-to-One (Book → Author)
class Author(models.Model):
    """Author model - the "one" side"""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Author'
        verbose_name_plural = 'Authors'
    
    def __str__(self):
        return self.name


class Book(models.Model):
    """Book model - the "many" side"""
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    publication_date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Many-to-One relationship (ForeignKey)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,  # If author deleted, books deleted too
        related_name='books',  # Access via author.books.all()
        help_text="The author of this book"
    )
    
    class Meta:
        ordering = ['-publication_date', 'title']
        indexes = [
            models.Index(fields=['author', 'publication_date']),
        ]
    
    def __str__(self):
        return self.title


# Example 2: Post with Categories and Comments
class Category(models.Model):
    """Post category"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name


class Post(models.Model):
    """Blog post"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    excerpt = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Many-to-One relationships
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,  # Don't delete posts if category deleted
        null=True,
        related_name='posts'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-published_at']
        indexes = [
            models.Index(fields=['author', 'status']),
            models.Index(fields=['category', 'published_at']),
        ]
    
    def __str__(self):
        return self.title


class Comment(models.Model):
    """Post comments - Many-to-One with Post"""
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,  # Delete comments if post deleted
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    content = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"


# Example 3: E-commerce (Order → Customer)
class Customer(models.Model):
    """Customer model"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer')
    phone = models.CharField(max_length=20)
    address = models.TextField()
    date_joined = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.user.username


class Product(models.Model):
    """Product model"""
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    is_available = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name


class Order(models.Model):
    """Order - Many-to-One with Customer"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,  # Don't allow customer deletion if orders exist
        related_name='orders'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} by {self.customer}"


class OrderItem(models.Model):
    """Order items - Many-to-One with Order and Product"""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,  # Can't delete product if it's in an order
        related_name='order_items'
    )
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Price at time of order
    
    class Meta:
        unique_together = [['order', 'product']]
    
    def __str__(self):
        return f"{self.quantity}x {self.product.name}"


# ============================================================
# USAGE EXAMPLES
# ============================================================

"""
# Creating Many-to-One relationships
# ===================================

# Example 1: Book and Author
author = Author.objects.create(
    name='John Doe',
    email='john@example.com',
    bio='Famous author',
    is_active=True
)

book1 = Book.objects.create(
    title='Python Guide',
    isbn='978-1234567890',
    publication_date='2024-01-15',
    price=29.99,
    author=author
)

book2 = Book.objects.create(
    title='Django Tutorial',
    isbn='978-0987654321',
    publication_date='2024-02-20',
    price=35.00,
    author=author
)

# Querying Many-to-One relationships
# ===================================

# Forward relationship: Book → Author
book = Book.objects.get(id=1)
print(book.author.name)  # "John Doe"
print(book.author.email)  # "john@example.com"

# Backward relationship: Author → Books
author = Author.objects.get(id=1)
all_books = author.books.all()  # Get all books by this author
first_book = author.books.first()
book_count = author.books.count()

# Using select_related for performance (prevents extra queries)
books = Book.objects.select_related('author').all()
for book in books:
    print(f"{book.title} by {book.author.name}")  # No extra query!

# Filtering with ForeignKey
# ==========================

# Filter books by author
johns_books = Book.objects.filter(author__name='John Doe')

# Filter books by author field
active_author_books = Book.objects.filter(author__is_active=True)

# Filter by multiple conditions
recent_johns_books = Book.objects.filter(
    author__name='John Doe',
    publication_date__gte='2024-01-01'
)

# Chained lookups
popular_authors = Author.objects.filter(books__price__lt=30).distinct()

# Ordering by ForeignKey
books = Book.objects.order_by('author__name', 'title')

# Counting related objects
# ========================

from django.db.models import Count, Avg

# Count books per author
authors_with_counts = Author.objects.annotate(book_count=Count('books'))
for author in authors_with_counts:
    print(f"{author.name}: {author.book_count} books")

# Average book price per author
authors_avg_price = Author.objects.annotate(
    avg_price=Avg('books__price')
)
for author in authors_avg_price:
    print(f"{author.name}: ${author.avg_price}")

# Example 2: Post with Comments
# ==============================

user = User.objects.create_user('writer', 'writer@example.com')
category = Category.objects.create(
    name='Technology',
    slug='technology',
    description='Tech-related posts'
)

post = Post.objects.create(
    title='Django Best Practices',
    slug='django-best-practices',
    content='Content here...',
    author=user,
    category=category,
    status='published'
)

comment1 = Comment.objects.create(
    post=post,
    author=user,
    content='Great post!',
    is_approved=True
)

comment2 = Comment.objects.create(
    post=post,
    author=user,
    content='Very helpful.',
    is_approved=True
)

# Access comments via post
post_comments = post.comments.filter(is_approved=True)

# Access posts via user
user_posts = user.posts.all()

# Access posts via category
tech_posts = category.posts.filter(status='published')

# Example 3: Orders and Customers
# ================================

customer = Customer.objects.create(
    user=user,
    phone='555-1234',
    address='123 Main St'
)

product = Product.objects.create(
    name='Laptop',
    description='High-performance laptop',
    price=999.99,
    stock=10
)

order = Order.objects.create(
    customer=customer,
    status='pending',
    total_amount=999.99
)

OrderItem.objects.create(
    order=order,
    product=product,
    quantity=1,
    price=999.99
)

# Access orders via customer
customer_orders = customer.orders.all()

# Access order items via order
order_items = order.items.all()

# Access orders via product
product_orders = product.order_items.all()

# Complex queries
# ===============

# All books with their authors (joins)
books_with_authors = Book.objects.select_related('author').all()

# All authors with their book counts
authors = Author.objects.prefetch_related('books').annotate(
    book_count=Count('books')
)

# Nested relationships
# Posts by specific author in a category
posts = Post.objects.filter(
    author__username='writer',
    category__name='Technology'
).select_related('author', 'category')

# Aggregation on related models
# Total sales for a customer
from django.db.models import Sum

total_sales = Order.objects.filter(
    customer=customer
).aggregate(total=Sum('total_amount'))

# Common patterns
# ===============

# Pattern 1: Filter based on related object existence
authors_with_books = Author.objects.filter(books__isnull=False).distinct()

# Pattern 2: Exclude based on related objects
authors_without_books = Author.objects.filter(books__isnull=True)

# Pattern 3: Order by related field count
from django.db.models import Count
top_authors = Author.objects.annotate(
    book_count=Count('books')
).order_by('-book_count')[:5]

# Pattern 4: Conditional filtering
recent_authors = Author.objects.filter(
    books__publication_date__gte='2024-01-01'
).distinct()

# Pattern 5: Using Q objects for complex queries
from django.db.models import Q

books = Book.objects.filter(
    Q(author__name__icontains='John') | Q(price__lt=30)
)
"""

