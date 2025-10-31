"""
Many-to-Many Relationship Examples

A Many-to-Many relationship means multiple records in both tables
can relate to each other.
"""

from django.db import models


# Example 1: Basic Many-to-Many (Books ↔ Authors)
class Author(models.Model):
    """Author model"""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    
    def __str__(self):
        return self.name


class Book(models.Model):
    """Book with many authors"""
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    
    # Many-to-Many relationship
    authors = models.ManyToManyField(
        Author,
        related_name='books'
    )
    
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return self.title


# Example 2: Students and Courses
class Student(models.Model):
    """Student model"""
    name = models.CharField(max_length=100)
    student_id = models.CharField(max_length=20, unique=True)
    email = models.EmailField()
    
    def __str__(self):
        return self.name


class Course(models.Model):
    """Course model"""
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    credits = models.IntegerField()
    
    # Many-to-Many with students
    students = models.ManyToManyField(
        Student,
        related_name='courses',
        blank=True  # Allow empty
    )
    
    def __str__(self):
        return f"{self.code} - {self.title}"


# Example 3: Tags and Posts
class Tag(models.Model):
    """Tag model"""
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name


class Post(models.Model):
    """Blog post"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    published_at = models.DateTimeField(null=True, blank=True)
    
    # Many-to-Many with tags
    tags = models.ManyToManyField(
        Tag,
        related_name='posts',
        blank=True
    )
    
    def __str__(self):
        return self.title


# Example 4: Groups and Permissions
class Group(models.Model):
    """User group"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name


class Permission(models.Model):
    """Permission model"""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    
    # Many-to-Many with groups
    groups = models.ManyToManyField(
        Group,
        related_name='permissions',
        blank=True
    )
    
    def __str__(self):
        return self.name


# ============================================================
# USAGE EXAMPLES
# ============================================================

"""
# Example 1: Books and Authors
# =============================

# Create authors
author1 = Author.objects.create(name='John Doe', email='john@example.com')
author2 = Author.objects.create(name='Jane Smith', email='jane@example.com')
author3 = Author.objects.create(name='Bob Johnson', email='bob@example.com')

# Create books
book1 = Book.objects.create(title='Python Guide', isbn='978-1234567890', price=29.99)
book2 = Book.objects.create(title='Django Tutorial', isbn='978-0987654321', price=35.00)
book3 = Book.objects.create(title='Advanced Python', isbn='978-1122334455', price=45.00)

# Add relationships (Method 1: add)
book1.authors.add(author1)  # Add one author
book1.authors.add(author1, author2)  # Add multiple authors
book2.authors.add(author1)
book3.authors.add(author2, author3)

# OR set all at once (Method 2: set)
book1.authors.set([author1, author2])

# Access relationships
# Forward: Book → Authors
print(book1.authors.all())  # QuerySet of authors
print(book1.authors.count())  # Number of authors
for author in book1.authors.all():
    print(author.name)

# Backward: Author → Books
print(author1.books.all())  # All books by author1
johns_books = author1.books.all()
for book in johns_books:
    print(book.title)

# Remove relationships
book1.authors.remove(author1)  # Remove one
book1.authors.clear()  # Remove all

# Check if relationship exists
if author1 in book1.authors.all():
    print("Author is associated with book")

# Query through Many-to-Many
# ===========================

# Find all books by an author
johns_books = Book.objects.filter(authors__name='John Doe')

# Find all authors of a book
python_authors = Author.objects.filter(books__title='Python Guide').distinct()

# Find books with multiple specific authors
both_books = Book.objects.filter(
    authors__name='John Doe'
).filter(
    authors__name='Jane Smith'
).distinct()

# Find authors who co-authored with John
johns_collaborators = Author.objects.filter(
    books__authors__name='John Doe'
).exclude(name='John Doe').distinct()


# Example 2: Students and Courses
# ================================

# Create students
student1 = Student.objects.create(
    name='Alice',
    student_id='STU001',
    email='alice@university.edu'
)
student2 = Student.objects.create(
    name='Bob',
    student_id='STU002',
    email='bob@university.edu'
)
student3 = Student.objects.create(
    name='Charlie',
    student_id='STU003',
    email='charlie@university.edu'
)

# Create courses
cs101 = Course.objects.create(
    code='CS101',
    title='Introduction to Computer Science',
    description='Basic CS concepts',
    credits=3
)
math201 = Course.objects.create(
    code='MATH201',
    title='Calculus I',
    description='Differential calculus',
    credits=4
)
eng202 = Course.objects.create(
    code='ENG202',
    title='Composition',
    description='Writing skills',
    credits=3
)

# Enroll students in courses
cs101.students.add(student1, student2)
math201.students.add(student1, student3)
eng202.students.add(student2)

# Query students in a course
cs101_students = cs101.students.all()

# Query courses for a student
alice_courses = student1.courses.all()
bob_courses = student2.courses.all()

# Students taking both CS101 and MATH201
both_courses = Student.objects.filter(
    courses=cs101
).filter(
    courses=math201
)

# Courses with no students
empty_courses = Course.objects.filter(students__isnull=True)


# Example 3: Tags and Posts
# ==========================

# Create tags
tag1 = Tag.objects.create(name='Python', slug='python')
tag2 = Tag.objects.create(name='Django', slug='django')
tag3 = Tag.objects.create(name='Web Development', slug='web-development')
tag4 = Tag.objects.create(name='Tutorial', slug='tutorial')

# Create posts
post1 = Post.objects.create(
    title='Django ORM Tutorial',
    slug='django-orm-tutorial',
    content='Learn Django ORM...'
)
post2 = Post.objects.create(
    title='Python Best Practices',
    slug='python-best-practices',
    content='Best practices in Python...'
)
post3 = Post.objects.create(
    title='Building Web Apps',
    slug='building-web-apps',
    content='How to build web apps...'
)

# Add tags to posts
post1.tags.add(tag2, tag3, tag4)  # Django, Web Dev, Tutorial
post2.tags.add(tag1, tag4)  # Python, Tutorial
post3.tags.add(tag1, tag3)  # Python, Web Dev

# Query posts by tags
django_posts = Post.objects.filter(tags__name='Django')
python_posts = tag1.posts.all()

# Posts with multiple tags
django_and_tutorial = Post.objects.filter(
    tags__name='Django'
).filter(
    tags__name='Tutorial'
).distinct()

# Count posts per tag
from django.db.models import Count
tags_with_counts = Tag.objects.annotate(post_count=Count('posts'))
for tag in tags_with_counts:
    print(f"{tag.name}: {tag.post_count} posts")

# Most used tags
popular_tags = Tag.objects.annotate(
    post_count=Count('posts')
).order_by('-post_count')[:5]


# Performance Optimization with prefetch_related
# ==============================================

# Without prefetch_related - N+1 queries problem
posts = Post.objects.all()
for post in posts:
    print(post.tags.all())  # Extra query for each post!

# With prefetch_related - efficient
posts = Post.objects.prefetch_related('tags').all()
for post in posts:
    print(post.tags.all())  # Already loaded, no extra queries!

# Nested prefetch for complex relationships
# Post → Tags → Related Posts
posts = Post.objects.prefetch_related(
    'tags',
    'tags__posts'
).all()


# Common Patterns
# ===============

# Pattern 1: Check if relationship exists
has_python_tag = post.tags.filter(name='Python').exists()

# Pattern 2: Get or create pattern with M2M
tag, created = Tag.objects.get_or_create(
    name='Machine Learning',
    defaults={'slug': 'machine-learning'}
)
post1.tags.add(tag)

# Pattern 3: Replace all relationships
post1.tags.set([tag1, tag2, tag3])

# Pattern 4: Add if not exists
if not post1.tags.filter(id=tag.id).exists():
    post1.tags.add(tag)

# Pattern 5: Remove all and add new
post1.tags.clear()
post1.tags.add(tag1, tag2)


# Aggregation Examples
# ====================

from django.db.models import Count, Avg, Max

# Count related objects
courses_with_students = Course.objects.annotate(
    student_count=Count('students')
).filter(student_count__gt=0)

# Average students per course
avg_students = Course.objects.aggregate(
    avg=Avg('students__id')
)

# Students with most courses
from django.db.models import Count
active_students = Student.objects.annotate(
    course_count=Count('courses')
).order_by('-course_count')[:10]


# Example 4: Groups and Permissions
# ==================================

# Create groups
admin_group = Group.objects.create(name='Administrators', description='Admin users')
editor_group = Group.objects.create(name='Editors', description='Editor users')
viewer_group = Group.objects.create(name='Viewers', description='View-only users')

# Create permissions
read_perm = Permission.objects.create(
    name='Read Content',
    code='read',
    description='Can read content'
)
edit_perm = Permission.objects.create(
    name='Edit Content',
    code='edit',
    description='Can edit content'
)
delete_perm = Permission.objects.create(
    name='Delete Content',
    code='delete',
    description='Can delete content'
)

# Assign permissions to groups
admin_group.permissions.add(read_perm, edit_perm, delete_perm)
editor_group.permissions.add(read_perm, edit_perm)
viewer_group.permissions.add(read_perm)

# Query permissions by group
admin_perms = admin_group.permissions.all()

# Query groups with permission
can_edit_groups = Group.objects.filter(permissions__code='edit')

# Groups with multiple permissions
power_groups = Group.objects.filter(
    permissions__code__in=['edit', 'delete']
).distinct()


# Advanced: Filtering Many-to-Many through related fields
# ========================================================

# Posts with tags that have more than 10 related posts
popular_tag_posts = Post.objects.filter(
    tags__posts__isnull=False
).distinct()

# Students in courses with more than 50 students
from django.db.models import Count
large_course_students = Student.objects.filter(
    courses__students__isnull=False
).annotate(
    course_count=Count('courses')
).filter(course_count__gt=2)
"""

