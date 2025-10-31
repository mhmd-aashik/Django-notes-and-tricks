"""
Self-Referential ForeignKey Examples

A self-referential ForeignKey means a model has a relationship with itself.
"""

from django.db import models
from django.contrib.auth.models import User


# Example 1: Employee Hierarchy (Manager → Employees)
class Employee(models.Model):
    """Employee with self-referential manager relationship"""
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    email = models.EmailField()
    
    # Self-referential ForeignKey
    manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,  # Don't delete employees if manager deleted
        null=True,
        blank=True,
        related_name='subordinates'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.position}"
    
    def get_all_subordinates(self):
        """Get all subordinates recursively"""
        subordinates = list(self.subordinates.all())
        for subordinate in subordinates:
            subordinates.extend(subordinate.get_all_subordinates())
        return subordinates


# Example 2: Comment Threading (Parent → Replies)
class Comment(models.Model):
    """Self-referential comment threading"""
    post_id = models.IntegerField()  # Foreign key to post
    author = models.CharField(max_length=100)
    content = models.TextField()
    
    # Self-referential for replies
    parent_comment = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,  # Delete replies if parent deleted
        null=True,
        blank=True,
        related_name='replies'
    )
    
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment by {self.author}"
    
    def get_reply_count(self):
        """Get total number of replies"""
        return self.replies.count()
    
    def is_top_level(self):
        """Check if this is a top-level comment"""
        return self.parent_comment is None


# Example 3: Category Hierarchy (Parent → Children)
class Category(models.Model):
    """Categories with parent-child relationships"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    
    # Self-referential for subcategories
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,  # Delete children if parent deleted
        null=True,
        blank=True,
        related_name='children'
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Categories'
    
    def __str__(self):
        return self.full_path
    
    @property
    def full_path(self):
        """Get full category path"""
        if self.parent:
            return f"{self.parent.full_path} > {self.name}"
        return self.name
    
    def get_all_children(self):
        """Get all descendant categories"""
        children = list(self.children.all())
        for child in children:
            children.extend(child.get_all_children())
        return children
    
    def is_root(self):
        """Check if this is a root category"""
        return self.parent is None


# Example 4: User Following (Followers → Following)
class UserProfile(models.Model):
    """User profile with follow relationship"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    
    # Self-referential for following
    following = models.ManyToManyField(
        'self',
        symmetrical=False,  # Following is not mutual
        related_name='followers'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_follower_count(self):
        """Get number of followers"""
        return self.followers.count()
    
    def get_following_count(self):
        """Get number of people following"""
        return self.following.count()
    
    def is_following(self, user_profile):
        """Check if following a user"""
        return self.following.filter(id=user_profile.id).exists()


# Example 5: Organization Structure (Department → Sub-Departments)
class Department(models.Model):
    """Organizational departments with hierarchy"""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    
    # Self-referential for department hierarchy
    parent_department = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='sub_departments'
    )
    
    manager = models.CharField(max_length=100)
    budget = models.DecimalField(max_digits=12, decimal_places=2)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def get_level(self):
        """Get hierarchy level"""
        level = 0
        parent = self.parent_department
        while parent:
            level += 1
            parent = parent.parent_department
        return level
    
    def get_all_ancestors(self):
        """Get all parent departments"""
        ancestors = []
        parent = self.parent_department
        while parent:
            ancestors.append(parent)
            parent = parent.parent_department
        return ancestors


# ============================================================
# USAGE EXAMPLES
# ============================================================

"""
# Example 1: Employee Hierarchy
# ==============================

# Create managers
ceo = Employee.objects.create(
    name='John CEO',
    position='Chief Executive Officer',
    email='ceo@company.com',
    manager=None
)

cto = Employee.objects.create(
    name='Jane CTO',
    position='Chief Technology Officer',
    email='cto@company.com',
    manager=ceo
)

manager = Employee.objects.create(
    name='Bob Manager',
    position='Engineering Manager',
    email='manager@company.com',
    manager=cto
)

employee = Employee.objects.create(
    name='Alice Developer',
    position='Software Developer',
    email='dev@company.com',
    manager=manager
)

# Querying hierarchy
print(employee.manager.name)  # "Bob Manager"
print(manager.subordinates.all())  # All employees reporting to manager

# Get all subordinates of CEO
all_under_ceo = ceo.get_all_subordinates()

# Find all managers
managers = Employee.objects.filter(subordinates__isnull=False).distinct()

# Count subordinates per employee
from django.db.models import Count
employees = Employee.objects.annotate(
    subordinate_count=Count('subordinates')
)


# Example 2: Comment Threading
# =============================

# Create post comments and replies
comment1 = Comment.objects.create(
    post_id=1,
    author='Alice',
    content='Great post!',
    parent_comment=None  # Top-level comment
)

reply1 = Comment.objects.create(
    post_id=1,
    author='Bob',
    content='I agree with Alice',
    parent_comment=comment1  # Reply to comment1
)

reply2 = Comment.objects.create(
    post_id=1,
    author='Charlie',
    content='Thanks for the reply',
    parent_comment=reply1  # Reply to reply
)

# Querying threads
# Top-level comments only
top_level = Comment.objects.filter(parent_comment__isnull=True)

# Replies to a specific comment
replies = comment1.replies.all()

# Get thread depth
def get_thread_depth(comment):
    depth = 0
    current = comment
    while current.parent_comment:
        depth += 1
        current = current.parent_comment
    return depth

# All approved top-level comments with their replies
approved_top_level = Comment.objects.filter(
    parent_comment__isnull=True,
    is_approved=True
).prefetch_related('replies')

for comment in approved_top_level:
    print(f"{comment.author}: {comment.content}")
    for reply in comment.replies.filter(is_approved=True):
        print(f"  → {reply.author}: {reply.content}")


# Example 3: Category Hierarchy
# ==============================

# Create category tree
electronics = Category.objects.create(
    name='Electronics',
    slug='electronics',
    parent=None
)

computers = Category.objects.create(
    name='Computers',
    slug='computers',
    parent=electronics
)

laptops = Category.objects.create(
    name='Laptops',
    slug='laptops',
    parent=computers
)

phones = Category.objects.create(
    name='Phones',
    slug='phones',
    parent=electronics
)

# Querying hierarchy
print(laptops.full_path)  # "Electronics > Computers > Laptops"

# Root categories
root_categories = Category.objects.filter(parent__isnull=True)

# Children of a category
electronics_children = electronics.children.all()

# All descendants
all_electronics = electronics.get_all_children()

# Leaf categories (no children)
leaf_categories = Category.objects.filter(children__isnull=True).distinct()

# Get category level
print(laptops.get_level())  # 2


# Example 4: User Following
# ==========================

# Create users
user1 = User.objects.create_user('alice', 'alice@example.com')
user2 = User.objects.create_user('bob', 'bob@example.com')
user3 = User.objects.create_user('charlie', 'charlie@example.com')

profile1 = UserProfile.objects.create(user=user1, bio='Alice bio')
profile2 = UserProfile.objects.create(user=user2, bio='Bob bio')
profile3 = UserProfile.objects.create(user=user3, bio='Charlie bio')

# Create following relationships
profile1.following.add(profile2)  # Alice follows Bob
profile1.following.add(profile3)  # Alice follows Charlie
profile2.following.add(profile3)  # Bob follows Charlie

# Querying
# Who follows Bob?
bob_followers = profile2.followers.all()

# Who is Alice following?
alice_following = profile1.following.all()

# Is Alice following Bob?
is_following = profile1.is_following(profile2)  # True

# Get follower counts
print(f"Bob has {profile2.get_follower_count()} followers")  # 1
print(f"Alice is following {profile1.get_following_count()} people")  # 2

# People that follow the same people as Alice
from django.db.models import Q
same_interests = UserProfile.objects.filter(
    following__in=profile1.following.all()
).exclude(id=profile1.id).distinct()


# Example 5: Department Hierarchy
# ================================

# Create department structure
engineering = Department.objects.create(
    name='Engineering',
    code='ENG',
    parent_department=None,
    manager='John Doe',
    budget=1000000
)

software_dev = Department.objects.create(
    name='Software Development',
    code='SOFT',
    parent_department=engineering,
    manager='Jane Smith',
    budget=500000
)

qa_department = Department.objects.create(
    name='Quality Assurance',
    code='QA',
    parent_department=engineering,
    manager='Bob Johnson',
    budget=200000
)

# Querying
# Get hierarchy level
print(software_dev.get_level())  # 1

# Get all sub-departments
engineering_subs = engineering.sub_departments.all()

# Get ancestors
software_dev_ancestors = software_dev.get_all_ancestors()

# Departments with no sub-departments
leaf_departments = Department.objects.filter(sub_departments__isnull=True)

# Aggregate budgets by level
from django.db.models import Sum
total_budget = Department.objects.aggregate(
    total=Sum('budget')
)


# Advanced Queries
# ================

# Find all root objects (no parent)
roots = Employee.objects.filter(manager__isnull=True)

# Find all leaf objects (no children)
leaves = Employee.objects.filter(subordinates__isnull=True).distinct()

# Get path to root
def get_path_to_root(obj, parent_attr='manager'):
    path = [obj]
    current = obj
    while getattr(current, parent_attr):
        current = getattr(current, parent_attr)
        path.append(current)
    return path

# Count at each level
from django.db.models import Count
level_counts = Department.objects.values('parent_department').annotate(
    count=Count('id')
)
"""

