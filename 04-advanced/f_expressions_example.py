"""
F() Expressions Examples

F() expressions perform database-level operations without loading objects into Python.
"""

from django.db import models
from django.db.models import F, ExpressionWrapper, DecimalField


# Sample Models
class Product(models.Model):
    name = models.CharField(max_length=200)
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    stock = models.IntegerField(default=0)
    
    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    views = models.IntegerField(default=0)
    likes = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    
    def __str__(self):
        return self.title


# ============================================================
# BASIC F() EXPRESSIONS
# ============================================================

"""
# Compare fields
# Find products where cost > price (loss-making)
loss_products = Product.objects.filter(cost__gt=F('price'))

# Products with profit margin > 100%
profitable = Product.objects.filter(price__gt=F('cost') * 2)

# Update fields based on other fields
# Increase all prices by 10%
Product.objects.update(price=F('price') * 1.1)

# Decrease stock when an order is created
Product.objects.filter(id=product_id).update(stock=F('stock') - 1)

# Complex calculations
# Set price to cost + 50%
Product.objects.update(price=F('cost') * 1.5)

# Calculate discount price
products = Product.objects.annotate(
    discount_price=F('price') - F('discount')
)
"""


# ============================================================
# UPDATE WITH F() EXPRESSIONS
# ============================================================

"""
# Increment/decrement fields
Book.objects.filter(id=1).update(views=F('views') + 1)
Book.objects.filter(id=1).update(views=F('views') - 1)

# Multiply
Product.objects.update(price=F('price') * 1.15)

# Divide
Product.objects.update(price=F('price') / 1.1)

# Multiple operations
Product.objects.update(
    price=F('cost') * 1.2,
    discount_price=F('price') - F('discount')
)

# Avoid race conditions
# Multiple users incrementing views won't lose data
Book.objects.filter(id=1).update(views=F('views') + 1)
"""


# ============================================================
# ANNOTATION WITH F() EXPRESSIONS
# ============================================================

"""
# Calculate profit margin
products = Product.objects.annotate(
    profit=F('price') - F('cost'),
    margin=F('price') - F('cost') / F('price') * 100
)

for product in products:
    print(f"{product.name}: ${product.profit} profit")

# Calculate popularity score
books = Book.objects.annotate(
    popularity=F('views') + F('likes') * 10
).order_by('-popularity')

# Calculate percentage
books = Book.objects.annotate(
    like_rate=F('likes') / F('views') * 100
).filter(views__gt=0)

# Complex calculations
products = Product.objects.annotate(
    discounted_price=F('price') - F('discount'),
    profit_margin=(F('price') - F('cost')) / F('price') * 100,
    total_value=F('price') * F('stock')
)
"""


# ============================================================
# EXPRESSION WRAPPER FOR TYPE HANDLING
# ============================================================

"""
# When mixing field types, use ExpressionWrapper
products = Product.objects.annotate(
    value=ExpressionWrapper(
        F('price') * F('stock'),
        output_field=DecimalField(max_digits=15, decimal_places=2)
    )
)

# Handle type conversions
books = Book.objects.annotate(
    engagement=ExpressionWrapper(
        F('likes').cast('float') / F('views').cast('float'),
        output_field=DecimalField(max_digits=5, decimal_places=2)
    )
)
"""


# ============================================================
# F() IN FILTERS
# ============================================================

"""
# Filter by calculated values
# Products where profit is greater than 50
profitable_products = Product.objects.filter(
    price__gt=F('cost') + 50
)

# Books where views are more than 10x likes
popular_books = Book.objects.filter(views__gt=F('likes') * 10)

# Products where discount is more than 20% of price
heavily_discounted = Product.objects.filter(
    discount__gt=F('price') * 0.2
)

# Complex conditions
products = Product.objects.filter(
    price__gt=F('cost') * 1.5,
    discount__lt=F('price') * 0.3
)
"""


# ============================================================
# F() WITH RELATED FIELDS
# ============================================================

"""
# Assuming Book has a ForeignKey to Author
class Author(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    author_age = models.IntegerField()  # Stored copy

# Copy related field values
Book.objects.update(author_age=F('author__age'))

# Filter based on related field comparison
books = Book.objects.filter(
    price__gt=F('author__age') * 2
)
"""


# ============================================================
# PRACTICAL EXAMPLES
# ============================================================

"""
# Example 1: E-commerce inventory update
def process_order(product_id, quantity):
    Product.objects.filter(id=product_id).update(
        stock=F('stock') - quantity
    )

# Example 2: Tracking popularity
def increment_views(book_id):
    Book.objects.filter(id=book_id).update(views=F('views') + 1)

def increment_likes(book_id):
    Book.objects.filter(id=book_id).update(likes=F('likes') + 1)

# Example 3: Price adjustments
def apply_discount_to_category(category, discount_percent):
    Product.objects.filter(category=category).update(
        price=F('price') * (1 - discount_percent / 100)
    )

# Example 4: Recalculating derived fields
def recalculate_all_margins():
    Product.objects.update(margin=(F('price') - F('cost')) / F('price') * 100)

# Example 5: Bulk operations
def bulk_update_prices(percentage_increase):
    Product.objects.all().update(price=F('price') * (1 + percentage_increase))

# Example 6: Calculate total value
products_with_value = Product.objects.annotate(
    total_value=ExpressionWrapper(
        F('price') * F('stock'),
        output_field=DecimalField(max_digits=15, decimal_places=2)
    )
).filter(total_value__gt=10000)

# Example 7: Ranking
products = Product.objects.annotate(
    profit=F('price') - F('cost')
).order_by('-profit')

# Example 8: Conditional updates
# Increase price of profitable products, decrease others
Product.objects.filter(price__gt=F('cost')).update(
    price=F('price') * 1.1
)
Product.objects.filter(price__lte=F('cost')).update(
    price=F('price') * 0.9
)
"""


# ============================================================
# COMBINING F() WITH OTHER EXPRESSIONS
# ============================================================

"""
from django.db.models import Avg, Count, Sum, Max, Min

# F() in aggregation
# Average profit margin
avg_margin = Product.objects.aggregate(
    avg_margin=Avg(F('price') - F('cost'))
)

# Total inventory value
total_value = Product.objects.aggregate(
    total=Sum(F('price') * F('stock'))
)

# F() with annotation and aggregation
products = Product.objects.annotate(
    profit=F('price') - F('cost')
).aggregate(
    avg_profit=Avg('profit'),
    max_profit=Max('profit')
)

# Combining F() with Q objects
from django.db.models import Q

products = Product.objects.filter(
    Q(price__gt=F('cost') * 1.5) | Q(stock__lt=10)
).annotate(
    profit=F('price') - F('cost')
)
"""


# ============================================================
# BEST PRACTICES
# ============================================================

"""
# 1. Use F() for atomic updates (avoids race conditions)
Book.objects.filter(id=1).update(views=F('views') + 1)  # Good
# Instead of:
book = Book.objects.get(id=1)
book.views += 1
book.save()  # Race condition possible

# 2. Use F() for database-level operations (more efficient)
Product.objects.update(price=F('price') * 1.1)  # Good
# Instead of:
for product in Product.objects.all():
    product.price *= 1.1
    product.save()  # N queries

# 3. Handle type conversions with ExpressionWrapper
products = Product.objects.annotate(
    value=ExpressionWrapper(
        F('price') * F('stock'),
        output_field=DecimalField()
    )
)

# 4. Use F() for filtering by calculated values
profitable = Product.objects.filter(price__gt=F('cost') * 1.2)

# 5. Combine F() with other expressions
products = Product.objects.annotate(
    margin=(F('price') - F('cost')) / F('price') * 100
).filter(margin__gt=20)

# 6. Avoid F() on Python operations
# F() expressions are evaluated in the database
# Don't use them for complex Python logic

# 7. Test F() expressions
# Some operations might not be supported by all databases
"""

