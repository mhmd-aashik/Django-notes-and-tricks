"""
One-to-One Relationship Examples

A One-to-One relationship means each record in one table
relates to exactly ONE record in another table.
"""

from django.db import models  # pyright: ignore[reportMissingImports]
from django.contrib.auth.models import User  # pyright: ignore[reportMissingImports]
from django.utils import timezone  # pyright: ignore[reportMissingImports]



# Example 1: User and Profile
class UserProfile(models.Model):
    """Extended user profile with One-to-One relationship"""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,  # If user deleted, profile deleted too
        related_name="profile",
        help_text="One-to-One with User",
    )
    bio = models.TextField(blank=True, max_length=500)
    location = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to="profiles/", blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)

    # Preferences
    theme = models.CharField(
        max_length=20,
        choices=[
            ("light", "Light"),
            ("dark", "Dark"),
            ("auto", "Auto"),
        ],
        default="auto",
    )
    language = models.CharField(max_length=10, default="en")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_profiles"
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def get_display_name(self):
        """Return user's display name or username"""
        if hasattr(self.user, "first_name") and self.user.first_name:
            return self.user.get_full_name()
        return self.user.username


# Example 2: Country and Capital
class Country(models.Model):
    """Country model"""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=3, unique=True)  # ISO code
    population = models.PositiveIntegerField()

    def __str__(self):
        return self.name


class Capital(models.Model):
    """Capital city with One-to-One to Country"""

    country = models.OneToOneField(
        Country, on_delete=models.CASCADE, related_name="capital"
    )
    name = models.CharField(max_length=100)
    population = models.PositiveIntegerField()
    founded_year = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.name}, Capital of {self.country.name}"


# Example 3: Store and StoreAddress
class Store(models.Model):
    """Store model"""

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class StoreAddress(models.Model):
    """Store address with One-to-One to Store"""

    store = models.OneToOneField(
        Store, on_delete=models.CASCADE, related_name="address"
    )
    street_address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default="USA")

    def __str__(self):
        return f"{self.store.name} - {self.city}, {self.state}"


# Example 4: Person and Passport
class Person(models.Model):
    """Person model"""

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    date_of_birth = models.DateField()

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Passport(models.Model):
    """Passport with One-to-One to Person"""

    person = models.OneToOneField(
        Person, on_delete=models.CASCADE, related_name="passport"
    )
    passport_number = models.CharField(max_length=20, unique=True)
    issue_date = models.DateField()
    expiry_date = models.DateField()
    issuing_country = models.CharField(max_length=100)

    def __str__(self):
        return f"Passport {self.passport_number} ({self.person})"

    def is_valid(self):
        """Check if passport is valid"""

        today = timezone.now().date()
        return self.expiry_date > today


# ============================================================
# USAGE EXAMPLES
# ============================================================

"""
# Creating One-to-One relationships

# Example 1: User and Profile
user = User.objects.create_user('john', 'john@example.com', 'password123')
profile = UserProfile.objects.create(
    user=user,
    bio='Software developer',
    location='San Francisco',
    theme='dark',
    phone_number='+1-555-1234'
)

# Accessing the relationship
print(user.profile.bio)  # Forward: User → Profile
print(profile.user.username)  # Backward: Profile → User

# Check if One-to-One exists
if hasattr(user, 'profile'):
    print(f"Profile exists: {user.profile.bio}")

# Get or create pattern (useful for One-to-One)
profile, created = UserProfile.objects.get_or_create(user=user)

# Example 2: Country and Capital
usa = Country.objects.create(name='United States', code='USA', population=331000000)
washington_dc = Capital.objects.create(
    country=usa,
    name='Washington D.C.',
    population=692683,
    founded_year=1790
)

# Access
print(usa.capital.name)  # "Washington D.C."
print(washington_dc.country.name)  # "United States"

# Example 3: Store and StoreAddress
store = Store.objects.create(
    name='Tech Shop',
    description='Electronics store',
    is_active=True
)
address = StoreAddress.objects.create(
    store=store,
    street_address='123 Main St',
    city='New York',
    state='NY',
    zip_code='10001',
    country='USA'
)

# Access
print(f"{store.name} is located at {store.address.street_address}")

# Example 4: Person and Passport
person = Person.objects.create(
    first_name='Jane',
    last_name='Doe',
    date_of_birth='1990-05-15'
)
passport = Passport.objects.create(
    person=person,
    passport_number='AB123456',
    issue_date='2020-01-01',
    expiry_date='2030-01-01',
    issuing_country='United States'
)

# Access and use methods
print(f"{person} has passport {person.passport.passport_number}")
print(f"Valid: {passport.is_valid()}")

# Queries with One-to-One
# ========================

# Filter users who have profiles
users_with_profiles = User.objects.filter(profile__isnull=False)

# Filter by profile field
dark_theme_users = User.objects.filter(profile__theme='dark')

# Filter profiles by user field
johns_profile = UserProfile.objects.filter(user__username='john')

# Select related for performance (prevents extra queries)
users = User.objects.select_related('profile').all()
for user in users:
    print(user.profile.bio)  # No extra query!

# Order by related field
users = User.objects.order_by('profile__location')

# Common patterns
# ===============

# Pattern 1: Check before accessing
try:
    profile = user.profile
except UserProfile.DoesNotExist:
    print("No profile exists")

# Pattern 2: Get or create
profile, created = UserProfile.objects.get_or_create(
    user=user,
    defaults={
        'bio': 'Default bio',
        'theme': 'light'
    }
)

# Pattern 3: Update or create
UserProfile.objects.update_or_create(
    user=user,
    defaults={'theme': 'dark', 'location': 'NYC'}
)

# Pattern 4: Delete related
user = User.objects.get(username='john')
if hasattr(user, 'profile'):
    user.profile.delete()  # Deletes profile
    # or
    user.delete()  # Deletes both user and profile (CASCADE)
"""
