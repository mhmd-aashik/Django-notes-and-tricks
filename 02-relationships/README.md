# Django Model Relationships - Complete Guide

Understanding relationships is crucial for designing effective Django applications. This guide covers all relationship types with practical examples.

## Table of Contents

1. [Relationship Types Overview](#overview)
2. [One-to-One Relationships](#one-to-one)
3. [Many-to-One (ForeignKey)](#many-to-one)
4. [Many-to-Many Relationships](#many-to-many)
5. [on_delete Options](#on-delete)
6. [Best Practices](#best-practices)

---

## Relationship Types Overview {#overview}

Django supports three main relationship types:

| Relationship | Django Field      | Use Case            | Example                           |
| ------------ | ----------------- | ------------------- | --------------------------------- |
| One-to-One   | `OneToOneField`   | Extend a model      | User → Profile                    |
| Many-to-One  | `ForeignKey`      | Child to parent     | Book → Author, Comment → Post     |
| Many-to-Many | `ManyToManyField` | Both sides multiple | Book → Authors, Student → Courses |

---

## One-to-One Relationships {#one-to-one}

A **One-to-One** relationship exists when each record in one table relates to exactly ONE record in another table.

### Use Cases

- User Profile (User → Profile)
- Country → Capital City
- Person → Passport

### Example

```python
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    """User profile extending User model"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True)
    phone_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
```

### Querying One-to-One

```python
# From User to Profile
user = User.objects.get(username='john')
profile = user.profile  # Access related profile

# From Profile to User
profile = Profile.objects.get(user__username='john')
user = profile.user  # Access related user

# Create with One-to-One
user = User.objects.create_user('jane', 'jane@example.com')
profile = Profile.objects.create(user=user, bio='Developer')

# Check if One-to-One exists
if hasattr(user, 'profile'):
    print(user.profile.bio)

# Get or create pattern
profile, created = Profile.objects.get_or_create(user=user)
```

### Complete One-to-One Example

See `01_one_to_one_example.py` for full working example.

---

## Many-to-One (ForeignKey) {#many-to-one}

A **Many-to-One** (or **Foreign Key**) relationship exists when many records in one table can relate to ONE record in another table.

### Use Cases

- Many Books → One Author
- Many Comments → One Post
- Many Orders → One Customer

### Basic Example

```python
from django.db import models

class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books'  # Books accessible via author.books.all()
    )
    publication_date = models.DateField()
    price = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return self.title
```

### ForeignKey Options Explained

```python
class Book(models.Model):
    # Basic ForeignKey
    author = models.ForeignKey(Author, on_delete=models.CASCADE)

    # With related_name (backward relation name)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')

    # With null=True (for optional relationships)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)

    # With blank=True (won't be required in forms)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)

    # With limit_choices_to (filter choices in admin)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        limit_choices_to={'is_active': True}
    )

    # Self-referential ForeignKey (comments replying to comments)
    parent_comment = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )
```

### Querying ForeignKey Relationships

```python
# Forward relationship (Book → Author)
book = Book.objects.get(id=1)
author_name = book.author.name  # Direct access

# Backward relationship (Author → Books)
author = Author.objects.get(id=1)
author_books = author.books.all()  # All books by this author

# Filtering by ForeignKey
books_by_john = Book.objects.filter(author__name='John Doe')
books_from_2024 = Book.objects.filter(author__name='John Doe', publication_date__year=2024)

# Ordering by ForeignKey
books = Book.objects.all().order_by('author__name', 'title')

# Exclude
books = Book.objects.exclude(author__is_active=False)

# Counting related objects
authors_with_book_count = Author.objects.annotate(
    book_count=Count('books')
)
```

### Accessing Foreign Key Fields

```python
# Direct access
book.author.name
book.author.email

# Using select_related (for performance)
books = Book.objects.select_related('author').all()
# Now accessing book.author.name doesn't trigger extra query

# Filtering through FK
johns_books = Book.objects.filter(author__name='John Doe')
cheap_books_by_john = Book.objects.filter(
    author__name='John Doe',
    price__lt=20
)
```

### Multiple ForeignKeys to Same Model

```python
class Article(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()

    # Multiple FK to same User model
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='articles_created'
    )
    edited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='articles_edited'
    )

# Querying
user = User.objects.get(id=1)
created_articles = user.articles_created.all()
edited_articles = user.articles_edited.all()
```

### Complete Many-to-One Examples

See `02_many_to_one_example.py` and `03_self_referential_example.py` for full examples.

---

## Many-to-Many Relationships {#many-to-many}

A **Many-to-Many** relationship exists when multiple records in both tables can relate to each other.

### Use Cases

- Books → Authors (one book can have multiple authors)
- Students → Courses (one student takes multiple courses)
- Tags → Posts (posts can have multiple tags)

### Basic Many-to-Many

```python
from django.db import models

class Author(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200)

    # Many-to-Many with Author
    authors = models.ManyToManyField(Author)

    def __str__(self):
        return self.title
```

### Querying Many-to-Many

```python
# Create instances
author1 = Author.objects.create(name='John Doe')
author2 = Author.objects.create(name='Jane Smith')
book = Book.objects.create(title='Python Guide')

# Add relationships
book.authors.add(author1)  # Add one
book.authors.add(author1, author2)  # Add multiple
book.authors.set([author1, author2])  # Set all

# Remove relationships
book.authors.remove(author1)
book.authors.clear()  # Remove all

# Check relationships
if author1 in book.authors.all():
    print("Author is associated")

# Count
book.authors.count()

# Query through M2M
books_with_john = Book.objects.filter(authors__name='John Doe')
johns_books = author1.book_set.all()  # All books by John
```

### Many-to-Many with Extra Fields (Through Model)

When you need extra data about the relationship itself:

```python
class Author(models.Model):
    name = models.CharField(max_length=100)

class Book(models.Model):
    title = models.CharField(max_length=200)
    authors = models.ManyToManyField(
        Author,
        through='BookAuthor',  # Intermediary model
        related_name='books'
    )

class BookAuthor(models.Model):
    """Intermediary model for Book-Author relationship"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)

    # Extra fields
    role = models.CharField(max_length=50)  # e.g., 'Primary', 'Co-author'
    contribution_percentage = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [['book', 'author']]
        ordering = ['-created_at']
```

### Querying with Through Model

```python
# Create relationships
book_author = BookAuthor.objects.create(
    book=book,
    author=author1,
    role='Primary Author',
    contribution_percentage=60
)

# Access through relationship
co_authors = BookAuthor.objects.filter(
    book=book,
    role='Co-author'
)

# Filter through M2M
books = Book.objects.filter(
    bookauthor__role='Primary Author'
)

# Query extra fields
primary_authors = Author.objects.filter(
    bookauthor__role='Primary Author'
).distinct()
```

### Using related_name

```python
class Tag(models.Model):
    name = models.CharField(max_length=50)

class Post(models.Model):
    title = models.CharField(max_length=200)
    tags = models.ManyToManyField(
        Tag,
        related_name='posts'  # Backward relation name
    )

# Usage
tag = Tag.objects.get(name='Python')
python_posts = tag.posts.all()  # All posts with this tag
```

### Many-to-Many with Limit Choices

```python
class ActiveAuthorManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

class Author(models.Model):
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    active_authors = ActiveAuthorManager()

class Book(models.Model):
    title = models.CharField(max_length=200)
    authors = models.ManyToManyField(
        Author,
        limit_choices_to={'is_active': True}
    )
```

### Prefetch for Performance

```python
# Without prefetch_related - N+1 queries problem
books = Book.objects.all()
for book in books:
    print(book.authors.all())  # Extra query for each book!

# With prefetch_related - efficient
books = Book.objects.prefetch_related('authors').all()
for book in books:
    print(book.authors.all())  # Already loaded, no extra queries!
```

### Complete Many-to-Many Examples

See `04_many_to_many_example.py` and `05_through_model_example.py` for full examples.

---

## on_delete Options {#on-delete}

The `on_delete` parameter determines what happens when the referenced object is deleted.

### Options Explained

#### 1. CASCADE (Most Common)

```python
author = models.ForeignKey(Author, on_delete=models.CASCADE)
# When author is deleted, all their books are deleted too
```

#### 2. PROTECT

```python
author = models.ForeignKey(Author, on_delete=models.PROTECT)
# Prevents deletion of author if they have books
# Raises ProtectedError
```

#### 3. SET_NULL

```python
author = models.ForeignKey(
    Author,
    on_delete=models.SET_NULL,
    null=True
)
# Sets author field to NULL when author is deleted
# Requires null=True
```

#### 4. SET_DEFAULT

```python
author = models.ForeignKey(
    Author,
    on_delete=models.SET_DEFAULT,
    default=1
)
# Sets author to default value when author is deleted
```

#### 5. SET() - to a function

```python
def get_deleted_author():
    return Author.objects.get_or_create(name='Deleted Author')[0]

author = models.ForeignKey(
    Author,
    on_delete=models.SET(get_deleted_author)
)
```

#### 6. DO_NOTHING

```python
author = models.ForeignKey(Author, on_delete=models.DO_NOTHING)
# Does nothing, can cause integrity errors
# Use with caution!
```

### Comparison Table

| on_delete   | Use Case               | Example                       |
| ----------- | ---------------------- | ----------------------------- |
| CASCADE     | Strong dependency      | Book → Author, Comment → Post |
| PROTECT     | Important relationship | Order → Customer              |
| SET_NULL    | Optional reference     | Book → Category (if optional) |
| SET_DEFAULT | Has fallback           | Post → Default Category       |
| SET()       | Has replacement        | Account → Deleted User        |
| DO_NOTHING  | Need manual handling   | Legacy systems                |

---

## Best Practices {#best-practices}

### 1. Always Set related_name

```python
# Good
author = models.ForeignKey(Author, related_name='books')

# Bad
author = models.ForeignKey(Author)  # Uses default 'book_set'
```

### 2. Use select_related for ForeignKey

```python
# Good - single query
books = Book.objects.select_related('author').all()

# Bad - multiple queries
books = Book.objects.all()
```

### 3. Use prefetch_related for ManyToMany

```python
# Good - efficient
books = Book.objects.prefetch_related('authors').all()

# Bad - N+1 queries
books = Book.objects.all()
```

### 4. Choose Appropriate on_delete

```python
# Think about data integrity
# CASCADE for strong dependencies
# SET_NULL for optional relationships
```

### 5. Use Through Model for Extra Data

```python
# When you need extra fields on relationship
authors = models.ManyToManyField(Author, through='BookAuthor')
```

### 6. Add Indexes

```python
class Meta:
    indexes = [
        models.Index(fields=['author', 'publication_date']),
    ]
```

### 7. Unique Together When Needed

```python
class Meta:
    unique_together = [['title', 'author']]
```

---

## Next Steps

- Review [QuerySet Operations](../03-querysets/README.md)
- Explore [Advanced Features](../04-advanced/README.md)
- See example files in this directory
