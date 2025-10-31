"""
Many-to-Many with Through Model Examples

Use a through model when you need extra fields on the
many-to-many relationship itself.
"""

from django.db import models
from django.contrib.auth.models import User


# Example 1: Book and Author with Role (Through Model)
class Author(models.Model):
    """Author model"""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    
    def __str__(self):
        return self.name


class Book(models.Model):
    """Book model"""
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    publication_date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Many-to-Many with Author through BookAuthor
    authors = models.ManyToManyField(
        'Author',
        through='BookAuthor',
        related_name='books'
    )
    
    def __str__(self):
        return self.title


class BookAuthor(models.Model):
    """Through model for Book-Author relationship"""
    # Role choices
    ROLE_CHOICES = [
        ('primary', 'Primary Author'),
        ('co_author', 'Co-Author'),
        ('contributor', 'Contributor'),
        ('editor', 'Editor'),
        ('translator', 'Translator'),
    ]
    
    # ForeignKeys to both models
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    
    # Extra fields about the relationship
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='co_author')
    contribution_percentage = models.IntegerField(
        validators=[models.functions.Min(0), models.functions.Max(100)]
    )
    royalty_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, help_text='Additional notes')
    
    class Meta:
        unique_together = [['book', 'author']]  # One relationship per book-author pair
        ordering = ['-created_at']
        verbose_name = 'Book Author'
        verbose_name_plural = 'Book Authors'
    
    def __str__(self):
        return f"{self.author.name} - {self.book.title} ({self.role})"


# Example 2: Student Enrollment with Grade
class Student(models.Model):
    """Student model"""
    name = models.CharField(max_length=100)
    student_id = models.CharField(max_length=20, unique=True)
    email = models.EmailField()
    
    # Many-to-Many with Course through Enrollment
    courses = models.ManyToManyField(
        'Course',
        through='Enrollment',
        related_name='students'
    )
    
    def __str__(self):
        return self.name


class Course(models.Model):
    """Course model"""
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    credits = models.IntegerField()
    
    def __str__(self):
        return f"{self.code} - {self.title}"


class Enrollment(models.Model):
    """Through model for Student-Course relationship"""
    # Grade choices
    GRADE_CHOICES = [
        ('A', 'A (90-100)'),
        ('B', 'B (80-89)'),
        ('C', 'C (70-79)'),
        ('D', 'D (60-69)'),
        ('F', 'F (Below 60)'),
        ('W', 'Withdrawn'),
        ('I', 'Incomplete'),
        ('P', 'Pass'),
    ]
    
    # ForeignKeys
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    
    # Extra fields
    enrollment_date = models.DateField(auto_now_add=True)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES, blank=True)
    midterm_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    final_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = [['student', 'course']]
        ordering = ['-enrollment_date']
    
    def __str__(self):
        return f"{self.student.name} - {self.course.code}"
    
    def calculate_grade(self):
        """Calculate grade based on scores"""
        if self.midterm_score and self.final_score:
            average = (self.midterm_score + self.final_score) / 2
            if average >= 90:
                return 'A'
            elif average >= 80:
                return 'B'
            elif average >= 70:
                return 'C'
            elif average >= 60:
                return 'D'
            else:
                return 'F'
        return None


# Example 3: User Group Membership with Permissions
class Group(models.Model):
    """Group model"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name


class UserGroupMembership(models.Model):
    """Through model for User-Group relationship"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    
    # Extra fields
    joined_date = models.DateTimeField(auto_now_add=True)
    role = models.CharField(
        max_length=20,
        choices=[
            ('member', 'Member'),
            ('admin', 'Administrator'),
            ('moderator', 'Moderator'),
        ],
        default='member'
    )
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = [['user', 'group']]
        ordering = ['-joined_date']
    
    def __str__(self):
        return f"{self.user.username} in {self.group.name}"


# ============================================================
# USAGE EXAMPLES
# ============================================================

"""
# Example 1: Book and Author with Role
# =====================================

# Create authors
author1 = Author.objects.create(name='John Doe', email='john@example.com')
author2 = Author.objects.create(name='Jane Smith', email='jane@example.com')
author3 = Author.objects.create(name='Bob Johnson', email='bob@example.com')

# Create books
book1 = Book.objects.create(
    title='Advanced Python',
    isbn='978-1234567890',
    publication_date='2024-01-15',
    price=49.99
)
book2 = Book.objects.create(
    title='Django Masterclass',
    isbn='978-0987654321',
    publication_date='2024-02-20',
    price=39.99
)

# Create relationships through BookAuthor
BookAuthor.objects.create(
    book=book1,
    author=author1,
    role='primary',
    contribution_percentage=60,
    royalty_percentage=50.00
)

BookAuthor.objects.create(
    book=book1,
    author=author2,
    role='co_author',
    contribution_percentage=40,
    royalty_percentage=30.00
)

BookAuthor.objects.create(
    book=book2,
    author=author1,
    role='primary',
    contribution_percentage=100,
    royalty_percentage=80.00
)

# Query through relationships
# ============================

# Get all authors of a book
book1_authors = book1.authors.all()

# Get all books by an author
author1_books = author1.books.all()

# Query through the through model
# Primary authors of book1
primary_authors = Author.objects.filter(
    bookauthor__book=book1,
    bookauthor__role='primary'
)

# Books where John is primary author
johns_primary_books = Book.objects.filter(
    bookauthor__author=author1,
    bookauthor__role='primary'
)

# Authors with high royalty percentage
high_royalty_authors = Author.objects.filter(
    bookauthor__royalty_percentage__gt=40
).distinct()

# Get through model data
book_author = BookAuthor.objects.get(book=book1, author=author1)
print(f"Role: {book_author.role}")
print(f"Contribution: {book_author.contribution_percentage}%")
print(f"Royalty: ${book_author.royalty_percentage}")

# Aggregation with through model
# ===============================

from django.db.models import Sum, Avg, Count

# Total royalties for an author
total_royalties = BookAuthor.objects.filter(
    author=author1
).aggregate(
    total=Sum('royalty_percentage')
)

# Average contribution per author
avg_contribution = BookAuthor.objects.filter(
    book=book1
).aggregate(
    avg=Avg('contribution_percentage')
)

# Count books per author
author_book_counts = Author.objects.annotate(
    book_count=Count('books')
).order_by('-book_count')

# Custom methods using through model
# ===================================

# Get primary author of a book
def get_primary_author(book):
    primary = BookAuthor.objects.filter(
        book=book,
        role='primary'
    ).first()
    return primary.author if primary else None


# Example 2: Student Enrollment with Grade
# =========================================

# Create students
student1 = Student.objects.create(
    name='Alice Johnson',
    student_id='STU001',
    email='alice@university.edu'
)
student2 = Student.objects.create(
    name='Bob Smith',
    student_id='STU002',
    email='bob@university.edu'
)

# Create courses
cs101 = Course.objects.create(
    code='CS101',
    title='Introduction to Computer Science',
    credits=3
)
math201 = Course.objects.create(
    code='MATH201',
    title='Calculus I',
    credits=4
)

# Create enrollments
enrollment1 = Enrollment.objects.create(
    student=student1,
    course=cs101,
    midterm_score=85.5,
    final_score=90.0,
    attendance_rate=95.0
)

enrollment2 = Enrollment.objects.create(
    student=student1,
    course=math201,
    midterm_score=78.0,
    final_score=82.0,
    attendance_rate=88.0
)

enrollment3 = Enrollment.objects.create(
    student=student2,
    course=cs101,
    midterm_score=92.0,
    final_score=95.0,
    attendance_rate=100.0
)

# Calculate and update grades
enrollment1.grade = enrollment1.calculate_grade()
enrollment1.save()

enrollment2.grade = enrollment2.calculate_grade()
enrollment2.save()

enrollment3.grade = enrollment3.calculate_grade()
enrollment3.save()

# Query through relationships
# ===========================

# Students enrolled in a course
cs101_students = cs101.students.all()

# Courses a student is enrolled in
alice_courses = student1.courses.all()

# Enrollments with grades
passed_courses = Enrollment.objects.filter(grade__in=['A', 'B', 'C'])
cs101_enrollments = Enrollment.objects.filter(course=cs101)

# Top students in CS101
top_cs101_students = Enrollment.objects.filter(
    course=cs101
).order_by('-final_score')

# Students with perfect attendance
perfect_attendance = Student.objects.filter(
    enrollment__attendance_rate=100
).distinct()

# Average grade per course
course_avg_grades = Course.objects.annotate(
    avg_final=Avg('enrollment__final_score')
)

# Students with GPA > 3.5
from django.db.models import Avg
high_gpa_students = Student.objects.annotate(
    gpa=Avg('enrollment__grade')
).filter(gpa__gt='B')


# Example 3: User Group Membership
# =================================

# Create groups
admin_group = Group.objects.create(name='Administrators')
editor_group = Group.objects.create(name='Editors')
viewer_group = Group.objects.create(name='Viewers')

# Create users
user1 = User.objects.create_user('john', 'john@example.com')
user2 = User.objects.create_user('jane', 'jane@example.com')
user3 = User.objects.create_user('bob', 'bob@example.com')

# Create memberships
UserGroupMembership.objects.create(
    user=user1,
    group=admin_group,
    role='admin'
)

UserGroupMembership.objects.create(
    user=user2,
    group=editor_group,
    role='moderator'
)

UserGroupMembership.objects.create(
    user=user3,
    group=viewer_group,
    role='member'
)

# Query active members of admin group
admin_members = admin_group.user_set.filter(
    usergroupmembership__is_active=True
)

# Groups user belongs to
johns_groups = user1.usergroupmembership_set.all()

# Admin users across all groups
all_admins = User.objects.filter(
    usergroupmembership__role='admin'
).distinct()


# Best Practices with Through Models
# ===================================

# 1. Always use unique_together
class Meta:
    unique_together = [['book', 'author']]

# 2. Index foreign keys for performance
class Meta:
    indexes = [
        models.Index(fields=['book', 'author']),
    ]

# 3. Use select_related for FK access
enrollments = Enrollment.objects.select_related(
    'student', 'course'
).all()

# 4. Filter through through model fields
primary_authors = Author.objects.filter(
    bookauthor__role='primary'
).distinct()

# 5. Use prefetch_related with through
books = Book.objects.prefetch_related(
    'authors',
    'bookauthor_set'
).all()
"""

