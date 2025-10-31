# Django ORM Cheat Sheet

Quick reference for common Django ORM operations.

## Models

```python
from django.db import models

class MyModel(models.Model):
    # Field types
    char_field = models.CharField(max_length=100)
    text_field = models.TextField()
    integer = models.IntegerField()
    decimal = models.DecimalField(max_digits=10, decimal_places=2)
    boolean = models.BooleanField(default=True)
    date = models.DateField()
    datetime = models.DateTimeField(auto_now_add=True)
    email = models.EmailField()
    url = models.URLField()

    # Relationships
    fk = models.ForeignKey(OtherModel, on_delete=models.CASCADE)
    m2m = models.ManyToManyField(OtherModel)
    o2o = models.OneToOneField(OtherModel, on_delete=models.CASCADE)
```

## CRUD Operations

### Create

```python
obj = MyModel.objects.create(field='value')
obj = MyModel(field='value')
obj.save()
MyModel.objects.bulk_create([obj1, obj2, obj3])
```

### Read

```python
all_objs = MyModel.objects.all()
one = MyModel.objects.get(id=1)
filtered = MyModel.objects.filter(field='value')
excluded = MyModel.objects.exclude(field='value')
first = MyModel.objects.first()
last = MyModel.objects.last()
count = MyModel.objects.count()
exists = MyModel.objects.filter(field='value').exists()
```

### Update

```python
obj.field = 'new_value'
obj.save()
MyModel.objects.filter(id=1).update(field='new_value')
```

### Delete

```python
obj.delete()
MyModel.objects.filter(field='value').delete()
MyModel.objects.all().delete()
```

## Field Lookups

```python
# Exact
objs = MyModel.objects.filter(field__exact='value')
objs = MyModel.objects.filter(field__iexact='value')  # Case-insensitive

# Comparison
objs = MyModel.objects.filter(field__gt=10)   # Greater than
objs = MyModel.objects.filter(field__gte=10)  # Greater or equal
objs = MyModel.objects.filter(field__lt=10)   # Less than
objs = MyModel.objects.filter(field__lte=10)  # Less or equal

# Text
objs = MyModel.objects.filter(field__contains='text')
objs = MyModel.objects.filter(field__icontains='text')  # Case-insensitive
objs = MyModel.objects.filter(field__startswith='text')
objs = MyModel.objects.filter(field__istartswith='text')
objs = MyModel.objects.filter(field__endswith='text')
objs = MyModel.objects.filter(field__iendswith='text')
objs = MyModel.objects.filter(field__regex=r'^pattern')
objs = MyModel.objects.filter(field__iregex=r'pattern')

# Date/Time
objs = MyModel.objects.filter(date__year=2024)
objs = MyModel.objects.filter(date__month=1)
objs = MyModel.objects.filter(date__day=15)
objs = MyModel.objects.filter(date__week=20)
objs = MyModel.objects.filter(date__gte='2024-01-01')
objs = MyModel.objects.filter(date__lte='2024-12-31')

# Null
objs = MyModel.objects.filter(field__isnull=True)
objs = MyModel.objects.filter(field__isnull=False)

# In
objs = MyModel.objects.filter(field__in=[1, 2, 3])
objs = MyModel.objects.filter(field__in=other_queryset)

# Range
objs = MyModel.objects.filter(field__range=(start, end))
```

## Related Field Lookups

```python
# Forward
objs = MyModel.objects.filter(fk__name='value')
objs = MyModel.objects.filter(fk__fk__name='value')

# Backward
other_objs = OtherModel.objects.filter(mymodel__name='value')

# Many-to-Many
objs = MyModel.objects.filter(m2m__name='value')
```

## Q Objects

```python
from django.db.models import Q

# OR
objs = MyModel.objects.filter(Q(field1='a') | Q(field2='b'))

# AND
objs = MyModel.objects.filter(Q(field1='a') & Q(field2='b'))

# NOT
objs = MyModel.objects.filter(~Q(field1='a'))

# Complex
objs = MyModel.objects.filter(
    Q(field1='a') | Q(field1='b'),
    Q(field2='c') | Q(field2='d')
)
```

## Ordering

```python
objs = MyModel.objects.order_by('field')           # Ascending
objs = MyModel.objects.order_by('-field')          # Descending
objs = MyModel.objects.order_by('field1', '-field2')
objs = MyModel.objects.order_by('?')               # Random
objs = MyModel.objects.order_by('field__lower')    # Case-insensitive
```

## Slicing

```python
first_5 = MyModel.objects.all()[:5]
skip_10 = MyModel.objects.all()[10:]
range_5_10 = MyModel.objects.all()[5:10]
first = MyModel.objects.first()
last = MyModel.objects.last()
latest = MyModel.objects.latest('date')
earliest = MyModel.objects.earliest('date')
```

## Aggregation

```python
from django.db.models import Avg, Count, Max, Min, Sum, StdDev

total = MyModel.objects.count()
count = MyModel.objects.aggregate(count=Count('id'))
avg = MyModel.objects.aggregate(avg=Avg('price'))
maximum = MyModel.objects.aggregate(max=Max('price'))
minimum = MyModel.objects.aggregate(min=Min('price'))
total = MyModel.objects.aggregate(total=Sum('price'))

# Multiple
stats = MyModel.objects.aggregate(
    count=Count('id'),
    avg=Avg('price'),
    max=Max('price'),
    min=Min('price')
)
```

## Annotation

```python
from django.db.models import Count, Avg, Sum

# Add calculated fields
objs = MyModel.objects.annotate(count=Count('related'))
objs = MyModel.objects.annotate(avg=Avg('related__field'))

# Group by
stats = MyModel.objects.values('category').annotate(
    count=Count('id'),
    avg=Avg('price')
)
```

## F Expressions

```python
from django.db.models import F

# Compare fields
objs = MyModel.objects.filter(price__gt=F('cost'))

# Update with F
MyModel.objects.update(price=F('price') * 1.1)
MyModel.objects.update(total=F('price') + F('shipping'))

# In annotation
objs = MyModel.objects.annotate(
    profit=F('price') - F('cost')
)
```

## Performance

```python
# select_related (ForeignKey, OneToOne)
objs = MyModel.objects.select_related('fk', 'o2o').all()

# prefetch_related (ManyToMany, Reverse FK)
objs = MyModel.objects.prefetch_related('m2m').all()

# Both
objs = MyModel.objects.select_related('fk').prefetch_related('m2m').all()

# Only specific fields
objs = MyModel.objects.only('field1', 'field2').all()

# Defer heavy fields
objs = MyModel.objects.defer('description').all()

# Values (as dict)
objs = MyModel.objects.values('field1', 'field2')

# Values list (as tuple)
objs = MyModel.objects.values_list('field1', flat=True)

# Exists (stops early)
exists = MyModel.objects.filter(field='value').exists()

# Iterator (large querysets)
for obj in MyModel.objects.iterator(chunk_size=1000):
    process(obj)
```

## Get or Create

```python
obj, created = MyModel.objects.get_or_create(
    field='value',
    defaults={'other_field': 'default_value'}
)

obj, created = MyModel.objects.update_or_create(
    field='value',
    defaults={'other_field': 'new_value'}
)
```

## Transactions

```python
from django.db import transaction

# Decorator
@transaction.atomic
def my_function():
    obj1.save()
    obj2.save()

# Context manager
with transaction.atomic():
    obj1.save()
    obj2.save()
```

## Subqueries

```python
from django.db.models import OuterRef, Subquery, Exists

# Exists
related = OtherModel.objects.filter(field='value')
objs = MyModel.objects.filter(Exists(related.filter(my_field=OuterRef('pk'))))

# Subquery
subq = OtherModel.objects.filter(my_field=OuterRef('pk'))[:1]
objs = MyModel.objects.annotate(latest=Subquery(subq.values('field')[:1]))
```

## Relationships

### ForeignKey

```python
# Forward
book.author.name

# Backward
author.books.all()
author.books.count()
```

### ManyToMany

```python
# Add
obj.m2m.add(other_obj)
obj.m2m.add(obj1, obj2, obj3)
obj.m2m.set([obj1, obj2])

# Remove
obj.m2m.remove(other_obj)
obj.m2m.clear()

# Check
other_obj in obj.m2m.all()

# Query
MyModel.objects.filter(m2m__name='value')
```

### OneToOne

```python
# Forward
user.profile.bio

# Backward
profile.user.username

# Check
hasattr(user, 'profile')
```

## on_delete Options

```python
models.CASCADE      # Delete related objects
models.PROTECT      # Prevent deletion
models.SET_NULL     # Set to NULL (null=True required)
models.SET_DEFAULT  # Set to default value
models.SET()        # Set to specific value
models.DO_NOTHING   # Do nothing (handle manually)
```

## Common Patterns

```python
# Soft delete
obj.is_active = False
obj.save()

# Pagination
from django.core.paginator import Paginator
paginator = Paginator(MyModel.objects.all(), 25)
page = paginator.get_page(1)

# Distinct
objs = MyModel.objects.filter(field='value').distinct()

# Conditional aggregation
from django.db.models import Case, When, IntegerField
objs = MyModel.objects.annotate(
    count=Count(
        Case(When(price__gt=50, then=1), output_field=IntegerField())
    )
)
```

## Model Meta Options

```python
class MyModel(models.Model):
    # Fields...

    class Meta:
        db_table = 'custom_table_name'
        ordering = ['-created_at', 'name']
        verbose_name = 'Model Name'
        verbose_name_plural = 'Model Names'
        unique_together = [['field1', 'field2']]
        indexes = [
            models.Index(fields=['field1', 'field2']),
        ]
        permissions = [
            ('can_edit', 'Can edit model'),
        ]
```

## Field Options

```python
field = models.CharField(
    max_length=100,
    blank=True,              # Form validation
    null=True,              # Database NULL
    default='value',        # Default value
    unique=True,            # Unique constraint
    db_index=True,          # Create index
    help_text='Help text',  # Admin help text
    verbose_name='Label'    # Human-readable name
)
```

## Choices

```python
STATUS_CHOICES = [
    ('draft', 'Draft'),
    ('published', 'Published'),
]

status = models.CharField(max_length=20, choices=STATUS_CHOICES)
```

## Django Admin Site

### Basic Registration

```python
from django.contrib import admin
from .models import MyModel

# Simple registration
admin.site.register(MyModel)

# With configuration
@admin.register(MyModel)
class MyModelAdmin(admin.ModelAdmin):
    list_display = ['field1', 'field2', 'field3']
    list_filter = ['field1', 'created_at']
    search_fields = ['field1', 'field2']
```

### Admin Class Options

```python
class MyModelAdmin(admin.ModelAdmin):
    # List display
    list_display = ['id', 'name', 'email', 'created_at']
    list_display_links = ['name', 'email']
    list_editable = ['status']
    list_filter = ['status', 'created_at', 'category']
    search_fields = ['name', 'email', 'description']
    list_per_page = 25
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    
    # Detail view
    fields = ['name', 'email', 'status']
    fieldsets = [
        ('Basic Info', {'fields': ['name', 'email']}),
        ('Status', {'fields': ['status', 'is_active']}),
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    # Actions
    actions = ['make_published', 'make_draft']
    
    def make_published(self, request, queryset):
        queryset.update(status='published')
    make_published.short_description = "Mark selected as published"
```

### Inline Admin

```python
# Tabular inline
class BookInline(admin.TabularInline):
    model = Book
    extra = 1

# Stacked inline
class BookInline(admin.StackedInline):
    model = Book
    extra = 1

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    inlines = [BookInline]
```

### Custom Admin Actions

```python
@admin.action(description='Mark as published')
def make_published(modeladmin, request, queryset):
    queryset.update(status='published')

class ArticleAdmin(admin.ModelAdmin):
    actions = [make_published]
```

### Custom Admin Views

```python
class MyModelAdmin(admin.ModelAdmin):
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('custom-action/', self.admin_site.admin_view(self.custom_view)),
        ]
        return custom_urls + urls
    
    def custom_view(self, request):
        # Custom view logic
        return HttpResponse("Custom view")
```

### Admin Filters

```python
# Custom filter
from django.contrib.admin import SimpleListFilter

class StatusFilter(SimpleListFilter):
    title = 'status'
    parameter_name = 'status'
    
    def lookups(self, request, model_admin):
        return [
            ('active', 'Active'),
            ('inactive', 'Inactive'),
        ]
    
    def queryset(self, request, queryset):
        if self.value() == 'active':
            return queryset.filter(is_active=True)
        elif self.value() == 'inactive':
            return queryset.filter(is_active=False)

class MyModelAdmin(admin.ModelAdmin):
    list_filter = [StatusFilter, 'created_at']
```

### Admin Display Methods

```python
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'price', 'formatted_price', 'status_color']
    
    def formatted_price(self, obj):
        return f"${obj.price:.2f}"
    formatted_price.short_description = 'Price'
    formatted_price.admin_order_field = 'price'
    
    def status_color(self, obj):
        if obj.status == 'published':
            return format_html('<span style="color: green;">Published</span>')
        return format_html('<span style="color: red;">Draft</span>')
    status_color.short_description = 'Status'
```

### Model Admin Inheritance

```python
class BaseAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at']
    readonly_fields = ['created_at', 'updated_at']

class MyModelAdmin(BaseAdmin):
    list_display = BaseAdmin.list_display + ['name', 'email']
```

### Admin Site Customization

```python
# In admin.py
from django.contrib import admin

admin.site.site_header = 'My Admin Site'
admin.site.site_title = 'My Admin'
admin.site.index_title = 'Welcome to Admin Panel'

# Customize admin site
from django.contrib.admin import AdminSite

class MyAdminSite(AdminSite):
    site_header = 'Custom Admin'
    site_title = 'Custom Admin'
    index_title = 'Custom Admin Panel'

admin_site = MyAdminSite(name='myadmin')
admin_site.register(MyModel, MyModelAdmin)
```

### Permissions and Security

```python
class MyModelAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return request.user.is_superuser
    
    def has_change_permission(self, request, obj=None):
        if obj and obj.owner == request.user:
            return True
        return request.user.is_staff
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(owner=request.user)
```

---

**Need more details?** See the full documentation in the README.md and example files!
