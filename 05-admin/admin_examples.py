"""
Django Admin Site - Complete Examples

This file demonstrates comprehensive Django Admin configurations and customizations.
Copy and adapt these examples to your own admin.py file.

To use:
1. Copy the model definitions to your models.py
2. Copy the admin classes to your admin.py
3. Run: python manage.py makemigrations
4. Run: python manage.py migrate
5. Run: python manage.py createsuperuser
6. Access: http://localhost:8000/admin/
"""

"""
IMPORTANT: This file contains example admin configurations.
You need to import your actual models or define them first.

Example imports:
    from myapp.models import Book, Author, Category, Review
    OR
    from .models import Book, Author, Category, Review
"""

from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django.utils.html import format_html
from django.urls import path, reverse
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Count, Avg, Sum
from django.utils.safestring import mark_safe

# TODO: Import your models here
# from .models import Book, Author, Category, Review
# For this example, we'll use placeholders - replace with your actual models

# ============================================================================
# MODEL DEFINITIONS (for reference)
# ============================================================================

"""
# Models to add to your models.py:

from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name

class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField()
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.user.get_full_name() or self.user.username

class Book(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    isbn = models.CharField(max_length=13, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    published_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Book'
        verbose_name_plural = 'Books'
    
    def __str__(self):
        return self.title

class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    reviewer_name = models.CharField(max_length=100)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.reviewer_name} - {self.book.title}"
"""

# ============================================================================
# BASIC ADMIN SETUP
# ============================================================================

# Simple registration
# admin.site.register(Book)

# Decorator registration (recommended)
# @admin.register(Book)
# class BookAdmin(admin.ModelAdmin):
#     pass

# ============================================================================
# COMPLETE BOOK ADMIN WITH ALL FEATURES
# ============================================================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'book_count']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    
    def book_count(self, obj):
        return obj.book_set.count()
    book_count.short_description = 'Number of Books'


class ReviewInline(admin.TabularInline):
    """Inline for editing reviews on book page"""
    model = Review
    extra = 1
    fields = ['reviewer_name', 'rating', 'comment', 'created_at']
    readonly_fields = ['created_at']
    can_delete = True
    show_change_link = True


class PriceRangeFilter(SimpleListFilter):
    """Custom filter for price ranges"""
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


class StatusFilter(SimpleListFilter):
    """Custom filter for book status"""
    title = 'status'
    parameter_name = 'status'
    
    def lookups(self, request, model_admin):
        return [
            ('draft', 'Draft'),
            ('published', 'Published'),
            ('archived', 'Archived'),
        ]
    
    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(status=self.value())
        return queryset


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    # ===== List Display Configuration =====
    list_display = [
        'id',
        'title',
        'author',
        'category',
        'formatted_price',
        'status_badge',
        'review_count',
        'average_rating',
        'published_date',
        'created_at',
        'view_link'
    ]
    
    list_display_links = ['title', 'author']
    list_editable = ['status']
    list_per_page = 25
    list_max_show_all = 200
    
    # ===== Filtering and Searching =====
    list_filter = [
        StatusFilter,
        PriceRangeFilter,
        'category',
        'published_date',
        ('author', admin.RelatedOnlyFieldListFilter),
    ]
    
    search_fields = ['title', 'description', 'isbn', 'author__user__username']
    search_help_text = 'Search by title, description, ISBN, or author name'
    date_hierarchy = 'published_date'
    
    # ===== Detail View Configuration =====
    fieldsets = [
        ('Basic Information', {
            'fields': ['title', 'slug', 'author', 'category', 'isbn'],
            'description': 'Core information about the book'
        }),
        ('Content', {
            'fields': ['description'],
            'classes': ['wide']
        }),
        ('Publishing', {
            'fields': ['status', 'published_date', 'price'],
            'classes': ['collapse']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        })
    ]
    
    readonly_fields = ['created_at', 'updated_at']
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ['author', 'category']
    
    # ===== Inlines =====
    inlines = [ReviewInline]
    
    # ===== Actions =====
    actions = [
        'make_published',
        'make_draft',
        'archive_books',
        'increase_price_10_percent',
        'export_selected_books',
    ]
    
    save_on_top = True
    ordering = ['-created_at']
    
    # ===== Custom Display Methods =====
    
    def formatted_price(self, obj):
        """Format price with currency symbol"""
        return f"${obj.price:.2f}"
    formatted_price.short_description = 'Price'
    formatted_price.admin_order_field = 'price'
    
    def status_badge(self, obj):
        """Display status with colored badge"""
        colors = {
            'published': '#28a745',
            'draft': '#6c757d',
            'archived': '#dc3545'
        }
        color = colors.get(obj.status, '#000000')
        return format_html(
            '<span style="background-color: {}; color: white; '
            'padding: 3px 8px; border-radius: 3px; font-size: 11px; '
            'font-weight: bold;">{}</span>',
            color,
            obj.get_status_display().upper()
        )
    status_badge.short_description = 'Status'
    
    def review_count(self, obj):
        """Show number of reviews"""
        count = obj.reviews.count()
        if count > 0:
            url = reverse('admin:app_review_changelist') + f'?book__id__exact={obj.id}'
            return format_html('<a href="{}">{} review{}</a>', url, count, 's' if count != 1 else '')
        return 'No reviews'
    review_count.short_description = 'Reviews'
    
    def average_rating(self, obj):
        """Calculate and display average rating"""
        ratings = obj.reviews.values_list('rating', flat=True)
        if ratings:
            avg = sum(ratings) / len(ratings)
            return format_html(
                '<span style="color: #ffc107;">★</span> {:.1f}/5',
                avg
            )
        return 'No ratings'
    average_rating.short_description = 'Avg Rating'
    
    def view_link(self, obj):
        """Link to public book view"""
        # Assuming you have a 'book_detail' URL name
        try:
            url = reverse('book_detail', args=[obj.slug])
            return format_html('<a href="{}" target="_blank">View Public</a>', url)
        except:
            return '-'
    view_link.short_description = 'Public View'
    
    # ===== Custom Admin Actions =====
    
    def make_published(self, request, queryset):
        """Mark selected books as published"""
        updated = queryset.update(status='published')
        self.message_user(
            request,
            f'{updated} book(s) were successfully marked as published.',
            messages.SUCCESS
        )
    make_published.short_description = "Mark selected books as published"
    
    def make_draft(self, request, queryset):
        """Mark selected books as draft"""
        updated = queryset.update(status='draft')
        self.message_user(
            request,
            f'{updated} book(s) were marked as draft.',
            messages.INFO
        )
    make_draft.short_description = "Mark selected books as draft"
    
    def archive_books(self, request, queryset):
        """Archive selected books"""
        updated = queryset.update(status='archived')
        self.message_user(
            request,
            f'{updated} book(s) were archived.',
            messages.WARNING
        )
    archive_books.short_description = "Archive selected books"
    
    def increase_price_10_percent(self, request, queryset):
        """Increase price by 10%"""
        updated = 0
        for book in queryset:
            book.price *= 1.10
            book.save()
            updated += 1
        
        self.message_user(
            request,
            f'Price increased by 10% for {updated} book(s).',
            messages.SUCCESS
        )
    increase_price_10_percent.short_description = "Increase price by 10%"
    
    def export_selected_books(self, request, queryset):
        """Export selected books as CSV"""
        import csv
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="books_export.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Title', 'Author', 'Price', 'Status', 'ISBN'])
        
        for book in queryset:
            writer.writerow([
                book.title,
                book.author,
                book.price,
                book.status,
                book.isbn
            ])
        
        return response
    export_selected_books.short_description = "Export selected books as CSV"
    
    # ===== Permission Methods =====
    
    def has_add_permission(self, request):
        """Only staff can add books"""
        return request.user.is_staff
    
    def has_change_permission(self, request, obj=None):
        """Users can only edit their own books, superusers can edit all"""
        if obj is None:
            return request.user.is_staff
        
        if request.user.is_superuser:
            return True
        
        # Assuming author has a user field
        return obj.author.user == request.user
    
    def has_delete_permission(self, request, obj=None):
        """Only superusers can delete"""
        return request.user.is_superuser
    
    # ===== Custom Queryset =====
    
    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('author', 'category').prefetch_related('reviews')
    
    # ===== Save Methods =====
    
    def save_model(self, request, obj, form, change):
        """Custom save logic"""
        if not change:  # New object
            # Auto-set published_date if status is published
            if obj.status == 'published' and not obj.published_date:
                from django.utils import timezone
                obj.published_date = timezone.now().date()
        
        super().save_model(request, obj, form, change)
    
    # ===== Custom URLs and Views =====
    
    def get_urls(self):
        """Add custom URLs to admin"""
        urls = super().get_urls()
        custom_urls = [
            path('statistics/', self.admin_site.admin_view(self.statistics_view)),
            path('book-analytics/', self.admin_site.admin_view(self.analytics_view)),
        ]
        return custom_urls + urls
    
    def statistics_view(self, request):
        """Custom statistics view"""
        stats = {
            'total_books': Book.objects.count(),
            'published_books': Book.objects.filter(status='published').count(),
            'draft_books': Book.objects.filter(status='draft').count(),
            'total_reviews': Review.objects.count(),
            'average_price': Book.objects.aggregate(Avg('price'))['price__avg'],
            'total_revenue': Book.objects.aggregate(Sum('price'))['price__sum'],
        }
        
        return render(request, 'admin/book_statistics.html', {
            'stats': stats,
            'title': 'Book Statistics'
        })
    
    def analytics_view(self, request):
        """JSON analytics endpoint"""
        data = {
            'books_by_status': dict(
                Book.objects.values('status')
                .annotate(count=Count('id'))
                .values_list('status', 'count')
            ),
            'books_by_category': dict(
                Book.objects.values('category__name')
                .annotate(count=Count('id'))
                .values_list('category__name', 'count')
            ),
            'top_authors': list(
                Author.objects.annotate(book_count=Count('books'))
                .order_by('-book_count')[:5]
                .values('user__username', 'book_count')
            )
        }
        return JsonResponse(data)


# ============================================================================
# AUTHOR ADMIN
# ============================================================================

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['user', 'book_count', 'website', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email', 'bio']
    readonly_fields = ['created_at']
    fieldsets = [
        ('User Information', {
            'fields': ['user']
        }),
        ('Profile', {
            'fields': ['bio', 'website']
        }),
        ('Metadata', {
            'fields': ['created_at'],
            'classes': ['collapse']
        })
    ]
    
    def book_count(self, obj):
        count = obj.books.count()
        if count > 0:
            url = reverse('admin:app_book_changelist') + f'?author__id__exact={obj.id}'
            return format_html('<a href="{}">{} book(s)</a>', url, count)
        return 'No books'
    book_count.short_description = 'Books'


# ============================================================================
# REVIEW ADMIN
# ============================================================================

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'reviewer_name', 'rating_stars', 'created_at']
    list_filter = ['rating', 'created_at', 'book']
    search_fields = ['reviewer_name', 'comment', 'book__title']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    
    fieldsets = [
        ('Review Details', {
            'fields': ['book', 'reviewer_name', 'rating', 'comment']
        }),
        ('Metadata', {
            'fields': ['created_at'],
            'classes': ['collapse']
        })
    ]
    
    def rating_stars(self, obj):
        """Display rating as stars"""
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #ffc107; font-size: 14px;">{}</span>',
            stars
        )
    rating_stars.short_description = 'Rating'


# ============================================================================
# ADMIN SITE CUSTOMIZATION
# ============================================================================

# Customize the default admin site
admin.site.site_header = 'Library Management System'
admin.site.site_title = 'Library Admin'
admin.site.index_title = 'Welcome to Library Administration'

# ============================================================================
# CUSTOM ADMIN SITE (Alternative)
# ============================================================================

"""
from django.contrib.admin import AdminSite

class MyAdminSite(AdminSite):
    site_header = 'My Custom Admin'
    site_title = 'My Admin'
    index_title = 'My Admin Panel'
    
    def get_urls(self):
        urls = super().get_urls()
        # Add custom URLs here
        return urls

# Create custom admin site instance
my_admin_site = MyAdminSite(name='myadmin')

# Register models with custom site
@admin.register(Book, site=my_admin_site)
class BookAdmin(admin.ModelAdmin):
    pass

# In urls.py:
from .admin import my_admin_site
urlpatterns = [
    path('myadmin/', my_admin_site.urls),
]
"""

# ============================================================================
# USAGE NOTES
# ============================================================================

"""
1. Copy model definitions to your models.py
2. Copy admin classes to your admin.py
3. Run migrations: python manage.py makemigrations && python manage.py migrate
4. Create superuser: python manage.py createsuperuser
5. Access admin: http://localhost:8000/admin/

Features demonstrated:
- List display customization
- Filtering and searching
- Inline editing
- Custom admin actions
- Custom filters
- Display methods with formatting
- Permission control
- Custom views and URLs
- Query optimization
- Admin site customization
"""
