from django.contrib import admin
from .models import UserProfile, FoodItem, Order, OrderItem


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email")
    list_select_related = ("user",)
    ordering = ("user__username",)


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "is_available",
    )

    list_filter = ("category", "is_available")
    search_fields = ("name", "description", "category")
    list_editable = ("price", "is_available")
    list_per_page = 15
    ordering = ("category", "name")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("food_item", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "order_type",
        "total_amount",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "order_type",
        "created_at",
    )

    search_fields = (
        "student__username",
        "student__email",
    )

    list_editable = ("status",)
    list_select_related = ("student",)
    list_per_page = 20
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    inlines = [OrderItemInline]

    readonly_fields = ("total_amount", "created_at")

    fieldsets = (
        ("Order Information", {
            "fields": (
                "student",
                "order_type",
                "table_number",
            )
        }),
        ("Payment and Status", {
            "fields": (
                "total_amount",
                "status",
                "created_at",
            )
        }),
    )

