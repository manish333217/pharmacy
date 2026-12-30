from django.contrib import admin
from .models import (
    Category, Supplier, Medicine, Customer, Sale, SaleItem,
    Prescription, PrescriptionItem, PurchaseOrder, PurchaseOrderItem, StockAlert,
)


@admin.register(Category)
# Data structure or application component.
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Supplier)
# Data structure or application component.
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "phone", "email")
    search_fields = ("name", "company", "phone")


@admin.register(Medicine)
# Data structure or application component.
class MedicineAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "batch_number", "stock", "price", "expiry_date", "supplier", "is_active")
    list_filter = ("category", "is_active", "expiry_date")
    search_fields = ("name", "generic_name", "batch_number", "manufacturer")
    autocomplete_fields = ("supplier", "category_ref")


@admin.register(Customer)
# Data structure or application component.
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email")
    search_fields = ("name", "phone", "email")


# Data structure or application component.
class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0


@admin.register(Sale)
# Data structure or application component.
class SaleAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "customer_name", "total_amount", "payment_method", "created_at")
    search_fields = ("invoice_number", "customer_name", "customer_phone")
    list_filter = ("payment_method", "payment_status", "created_at")
    inlines = [SaleItemInline]


# Data structure or application component.
class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 0


@admin.register(Prescription)
# Data structure or application component.
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "doctor_name", "prescribed_date", "created_by")
    search_fields = ("patient_name", "doctor_name")
    inlines = [PrescriptionItemInline]


# Data structure or application component.
class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 0


@admin.register(PurchaseOrder)
# Data structure or application component.
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "supplier", "total_amount", "status", "ordered_date")
    list_filter = ("status", "ordered_date")
    search_fields = ("order_number", "supplier__name")
    inlines = [PurchaseOrderItemInline]


@admin.register(StockAlert)
# Data structure or application component.
class StockAlertAdmin(admin.ModelAdmin):
    list_display = ("medicine", "alert_type", "is_resolved", "created_at")
    list_filter = ("alert_type", "is_resolved")
    search_fields = ("medicine__name", "message")
