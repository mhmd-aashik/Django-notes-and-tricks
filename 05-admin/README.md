# Django Admin Site - Complete Guide

This directory contains comprehensive examples and explanations of Django's Admin Site - the automatic admin interface that Django provides for managing your models.

## Table of Contents

1. [Introduction to Django Admin](#introduction)
2. [Basic Setup](#basic-setup)
3. [ModelAdmin Options](#modeladmin-options)
4. [Inline Admin](#inline-admin)
5. [Custom Admin Actions](#custom-admin-actions)
6. [Admin Filters](#admin-filters)
7. [Custom Admin Views](#custom-admin-views)
8. [Permissions and Security](#permissions-and-security)
9. [Examples](#examples)

---

## Introduction to Django Admin {#introduction}

Django's Admin Site is an automatically-generated interface that provides:

- **CRUD Operations**: Create, Read, Update, Delete models
- **User Authentication**: Built-in user management
- **Permission System**: Fine-grained access control
- **Customization**: Highly customizable interface

### Benefits

- **Rapid Development**: Get an admin interface in minutes
- **No Frontend Code**: Fully functional without writing HTML/CSS/JS
- **Production Ready**: Secure and battle-tested
- **Extensible**: Customize to match your needs

---

## Basic Setup {#basic-setup}

### 1. Create Superuser

```bash
python manage.py createsuperuser
```

### 2. Register Models

```python
# In your app's admin.py
from django.contrib import admin
from .models import Book, Author

# Simple registration
admin.site.register(Book)
admin.site.register(Author)
```

### 3. Access Admin Site

Navigate to `http://localhost:8000/admin/` and log in with your superuser credentials.

### 4. Decorator Registration

```python
from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    pass
```

---

## ModelAdmin Options {#modeladmin-options}

### List Display Configuration

```python
class BookAdmin(admin.ModelAdmin):
    # Display columns in list view
    list_display = ['id', 'title', 'author', 'price', 'published_date']

    # Which fields are clickable links
    list_display_links = ['title', 'author']

    # Fields editable directly in list view
    list_editable = ['price', 'status']

    # Number of items per page
    list_per_page = 25

    # Default ordering
    ordering = ['-published_date', 'title']

    # Maximum items to show in list view
    list_max_show_all = 200
```

### Filtering and Searching

```python
class BookAdmin(admin.ModelAdmin):
    # Filters in the sidebar
    list_filter = ['status', 'category', 'published_date', 'author']

    # Search fields (searches across multiple fields)
    search_fields = ['title', 'description', 'author__name']

    # Date hierarchy (calendar widget)
    date_hierarchy = 'published_date'

    # Search help text
    search_help_text = 'Search by title, description, or author name'
```

### Detail View Configuration

```python
class BookAdmin(admin.ModelAdmin):
    # Fields shown in detail view (order matters)
    fields = ['title', 'author', 'price', 'description', 'status']

    # Group fields into sections
    fieldsets = [
        ('Basic Information', {
            'fields': ['title', 'author', 'isbn'],
            'description': 'Core book information'
        }),
        ('Publishing', {
            'fields': ['published_date', 'status', 'price'],
            'classes': ['collapse']  # Collapsed by default
        }),
        ('Content', {
            'fields': ['description', 'tags']
        })
    ]

    # Read-only fields
    readonly_fields = ['created_at', 'updated_at', 'slug']

    # Save buttons position
    save_on_top = True

    # Autocomplete (for ForeignKey fields)
    autocomplete_fields = ['author', 'category']
```

---

## Inline Admin {#inline-admin}

Inline admin allows you to edit related models on the same page.

### Tabular Inline (Table Format)

```python
from django.contrib.admin import TabularInline

class BookInline(admin.TabularInline):
    model = Book
    extra = 1  # Number of empty forms to show
    fields = ['title', 'price', 'status']
    readonly_fields = ['created_at']

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    inlines = [BookInline]
    list_display = ['name', 'email', 'total_books']

    def total_books(self, obj):
        return obj.books.count()
    total_books.short_description = 'Total Books'
```

### Stacked Inline (Vertical Stack)

```python
from django.contrib.admin import StackedInline

class BookInline(admin.StackedInline):
    model = Book
    extra = 1
    fields = ['title', 'price', 'description']
```

### Custom Inline Options

```python
class BookInline(admin.TabularInline):
    model = Book
    extra = 0  # No empty forms
    max_num = 10  # Maximum number of objects
    can_delete = True  # Allow deletion
    show_change_link = True  # Show link to detail page
    verbose_name = 'Book'
    verbose_name_plural = 'Books'

    # Filter the queryset
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(status='published')
```

---

## Custom Admin Actions {#custom-admin-actions}

Admin actions allow bulk operations on selected objects.

### Basic Action

```python
class BookAdmin(admin.ModelAdmin):
    actions = ['make_published', 'make_draft', 'increase_price']

    def make_published(self, request, queryset):
        updated = queryset.update(status='published')
        self.message_user(
            request,
            f'{updated} books were marked as published.'
        )
    make_published.short_description = "Mark selected books as published"

    def make_draft(self, request, queryset):
        queryset.update(status='draft')
    make_draft.short_description = "Mark selected books as draft"

    def increase_price(self, request, queryset):
        for book in queryset:
            book.price *= 1.1  # 10% increase
            book.save()
        self.message_user(request, 'Prices increased by 10%')
    increase_price.short_description = "Increase price by 10%"
```

### Action with Confirmation

```python
from django.contrib import messages
from django.shortcuts import redirect

class BookAdmin(admin.ModelAdmin):
    actions = ['bulk_delete']

    def bulk_delete(self, request, queryset):
        count = queryset.count()
        if 'apply' in request.POST:
            queryset.delete()
            messages.success(request, f'{count} books deleted.')
            return redirect(request.path)

        return render(request, 'admin/confirm_bulk_delete.html', {
            'books': queryset,
            'count': count
        })
    bulk_delete.short_description = "Delete selected books"
```

### Decorator Style Actions

```python
from django.contrib import admin

@admin.action(description='Mark selected as published')
def make_published(modeladmin, request, queryset):
    queryset.update(status='published')

class BookAdmin(admin.ModelAdmin):
    actions = [make_published]
```

---

## Admin Filters {#admin-filters}

### Built-in Filters

```python
class BookAdmin(admin.ModelAdmin):
    list_filter = [
        'status',              # Choice field filter
        'published_date',     # Date filter
        'author',             # ForeignKey filter
        'category',           # ForeignKey filter
        ('author', admin.RelatedOnlyFieldListFilter),  # Only show authors with books
    ]
```

### Custom Filter

```python
from django.contrib.admin import SimpleListFilter

class PriceRangeFilter(SimpleListFilter):
    title = 'price range'
    parameter_name = 'price_range'

    def lookups(self, request, model_admin):
        return [
            ('0-20', 'Under $20'),
            ('20-50', '$20 - $50'),
            ('50-100', '$50 - $100'),
            ('100+', 'Over $100'),
        ]

    def queryset(self, request, queryset):
        if self.value() == '0-20':
            return queryset.filter(price__lt=20)
        elif self.value() == '20-50':
            return queryset.filter(price__gte=20, price__lt=50)
        elif self.value() == '50-100':
            return queryset.filter(price__gte=50, price__lt=100)
        elif self.value() == '100+':
            return queryset.filter(price__gte=100)
        return queryset

class BookAdmin(admin.ModelAdmin):
    list_filter = [PriceRangeFilter, 'status', 'published_date']
```

---

## Custom Admin Views {#custom-admin-views}

### Adding Custom URLs

```python
from django.urls import path
from django.http import HttpResponse

class BookAdmin(admin.ModelAdmin):
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('export/', self.admin_site.admin_view(self.export_view)),
            path('statistics/', self.admin_site.admin_view(self.stats_view)),
        ]
        return custom_urls + urls

    def export_view(self, request):
        # Custom export logic
        books = Book.objects.all()
        # ... export code ...
        return HttpResponse("Export completed")

    def stats_view(self, request):
        from django.db.models import Count, Avg
        stats = Book.objects.aggregate(
            total=Count('id'),
            avg_price=Avg('price')
        )
        return render(request, 'admin/book_stats.html', {'stats': stats})
```

---

## Permissions and Security {#permissions-and-security}

### Permission Methods

```python
class BookAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        # Only superusers can add
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        # Users can only edit their own books
        if obj is None:
            return request.user.is_staff
        return obj.author == request.user or request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        # Everyone can view
        return request.user.is_staff
```

### Filtering Queryset by User

```python
class BookAdmin(admin.ModelAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # Users only see their own books
        return qs.filter(author__user=request.user)

    def save_model(self, request, obj, form, change):
        # Automatically set author when creating
        if not change:
            obj.author = request.user.author_profile
        super().save_model(request, obj, form, change)
```

---

## Display Methods {#display-methods}

Add computed or formatted fields to the list display.

```python
from django.utils.html import format_html
from django.urls import reverse

class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'formatted_price', 'status_badge', 'view_link']

    def formatted_price(self, obj):
        return f"${obj.price:.2f}"
    formatted_price.short_description = 'Price'
    formatted_price.admin_order_field = 'price'  # Make it sortable

    def status_badge(self, obj):
        colors = {
            'published': 'green',
            'draft': 'gray',
            'archived': 'red'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.status.upper()
        )
    status_badge.short_description = 'Status'

    def view_link(self, obj):
        url = reverse('book_detail', args=[obj.pk])
        return format_html('<a href="{}" target="_blank">View</a>', url)
    view_link.short_description = 'Public View'
```

---

## Admin Site Customization {#admin-site-customization}

### Customize Default Admin Site

```python
# In admin.py
from django.contrib import admin

admin.site.site_header = 'My Library Admin'
admin.site.site_title = 'Library Admin'
admin.site.index_title = 'Welcome to Library Administration'
admin.site.site_url = 'http://example.com'
```

### Create Custom Admin Site

```python
from django.contrib.admin import AdminSite

class MyAdminSite(AdminSite):
    site_header = 'My Custom Admin'
    site_title = 'My Admin'
    index_title = 'My Admin Panel'
    site_url = 'http://example.com'

    def get_urls(self):
        urls = super().get_urls()
        # Add custom URLs
        return urls

# Create instance
admin_site = MyAdminSite(name='myadmin')

# Register models
admin_site.register(Book, BookAdmin)
admin_site.register(Author, AuthorAdmin)

# In urls.py
from .admin import admin_site
urlpatterns = [
    path('myadmin/', admin_site.urls),
]
```

---

## Complete Example

See `admin_examples.py` for complete working examples.

### Usage Tips

1. **Use list_display**: Always customize list_display for better UX
2. **Add search**: Enable search_fields for large datasets
3. **Set filters**: Use list_filter for common queries
4. **Inline editing**: Use inlines for related models
5. **Custom actions**: Create bulk operations for common tasks
6. **Security**: Always implement proper permissions
7. **Performance**: Use select_related/prefetch_related in custom methods

---

## Best Practices

1. **Never expose sensitive data** in list_display or readonly_fields
2. **Always implement permissions** for production
3. **Use fieldsets** for better organization
4. **Add help_text** to model fields (shows in admin)
5. **Use verbose_name** in models (better admin labels)
6. **Group related actions** together
7. **Test admin permissions** thoroughly
8. **Use custom filters** for complex filtering needs
9. **Optimize querysets** in custom methods
10. **Document custom methods** with docstrings

---

## Next Steps

- Explore [QuerySet Operations](../03-querysets/README.md)
- Check [Advanced Features](../04-advanced/README.md)
- Review [Complete Examples](../EXAMPLES/)

---

**Happy Admin Customizing!** 🎨
