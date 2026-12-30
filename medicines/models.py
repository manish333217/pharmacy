# Import required modules
from datetime import date, timedelta

from django.conf import settings
from django.db import models


# Category model for medicine classification
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]


# Supplier information
class Supplier(models.Model):
    name = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()
    gst_number = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.company}"

    class Meta:
        ordering = ["name"]


# Medicine inventory model
class Medicine(models.Model):

    CATEGORY_CHOICES = [
        ("tablet", "Tablet"),
        ("capsule", "Capsule"),
        ("syrup", "Syrup"),
        ("injection", "Injection"),
        ("ointment", "Ointment"),
        ("cream", "Cream"),
        ("drops", "Drops"),
        ("inhaler", "Inhaler"),
        ("other", "Other"),
    ]

    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="tablet"
    )

    category_ref = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="medicines"
    )

    manufacturer = models.CharField(max_length=200)

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name="medicines"
    )

    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    expiry_date = models.DateField()
    batch_number = models.CharField(max_length=50)
    dosage = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.batch_number})"

    # Check whether medicine expires within 30 days
    def is_expiring_soon(self):
        today = date.today()
        return bool(
            self.expiry_date
            and today < self.expiry_date <= today + timedelta(days=30)
        )

    # Check whether medicine has expired
    def is_expired(self):
        return bool(
            self.expiry_date
            and self.expiry_date <= date.today()
        )

    # Check whether medicine stock is low
    @property
    def is_low_stock(self):
        return self.stock <= self.reorder_level

    class Meta:
        ordering = ["name", "expiry_date"]

        # Prevent negative stock and reorder levels
        constraints = [
            models.CheckConstraint(
                condition=models.Q(stock__gte=0),
                name="medicine_stock_nonnegative"
            ),
            models.CheckConstraint(
                condition=models.Q(reorder_level__gte=0),
                name="medicine_reorder_nonnegative"
            ),
        ]


# Customer information
class Customer(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


# Sales transaction model
class Sale(models.Model):

    PAYMENT_METHODS = [
        ("cash", "Cash"),
        ("card", "Card"),
        ("upi", "UPI"),
        ("insurance", "Insurance"),
    ]

    invoice_number = models.CharField(max_length=50, unique=True)
    customer_name = models.CharField(max_length=200)
    customer_phone = models.CharField(max_length=15, blank=True)

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default="cash"
    )

    payment_status = models.CharField(
        max_length=20,
        default="paid"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.customer_name}"

    class Meta:
        ordering = ["-created_at"]


# Individual medicines included in a sale
class SaleItem(models.Model):

    sale = models.ForeignKey(
        Sale,
        on_delete=models.CASCADE,
        related_name="items"
    )

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.PROTECT
    )

    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.medicine.name} x {self.quantity}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name="sale_item_quantity_positive"
            ),
        ]


# Prescription information
class Prescription(models.Model):

    patient_name = models.CharField(max_length=200)
    patient_age = models.IntegerField()
    patient_gender = models.CharField(max_length=10)
    doctor_name = models.CharField(max_length=200)
    doctor_contact = models.CharField(max_length=15, blank=True)
    prescribed_date = models.DateField()
    notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Prescription for {self.patient_name} - {self.prescribed_date}"

    class Meta:
        ordering = ["-prescribed_date"]


# Medicines prescribed to a patient
class PrescriptionItem(models.Model):

    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="items"
    )

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.PROTECT
    )

    dosage = models.CharField(max_length=50)
    frequency = models.CharField(max_length=100)
    duration = models.CharField(max_length=50)
    instructions = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.medicine.name} - {self.dosage}"


# Purchase order model
class PurchaseOrder(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("received", "Received"),
        ("cancelled", "Cancelled"),
    ]

    order_number = models.CharField(max_length=50, unique=True)

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    ordered_date = models.DateField(auto_now_add=True)
    received_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"PO {self.order_number} - {self.supplier.name}"

    class Meta:
        ordering = ["-ordered_date"]


# Items included in a purchase order
class PurchaseOrderItem(models.Model):

    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name="items"
    )

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.PROTECT
    )

    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.medicine.name} x {self.quantity}"


# Medicine stock and expiry alerts
class StockAlert(models.Model):

    ALERT_TYPES = [
        ("low_stock", "Low stock"),
        ("expiry", "Expiry"),
        ("expired", "Expired"),
    ]

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="alerts"
    )

    alert_type = models.CharField(
        max_length=20,
        choices=ALERT_TYPES
    )

    message = models.TextField()
    is_resolved = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.medicine.name} - {self.alert_type}"

    class Meta:
        ordering = ["-created_at"]