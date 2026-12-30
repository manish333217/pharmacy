from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Category, Supplier, Medicine, Sale, SaleItem


# Data structure or application component.
class PharmacyModelTests(TestCase):
# Handles the operation described by the function name.
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="tester", password="TestPass123!")
        self.supplier = Supplier.objects.create(
            name="Test Contact", company="Test Pharma", phone="9999999999",
            email="test@example.com", address="Hyderabad",
        )
        self.medicine = Medicine.objects.create(
            name="Test Tablet", manufacturer="Test Labs", supplier=self.supplier,
            price=Decimal("12.50"), stock=20, reorder_level=5,
            expiry_date=date.today() + timedelta(days=120), batch_number="BATCH-001",
        )

# Handles the operation described by the function name.
    def test_medicine_string(self):
        self.assertEqual(str(self.medicine), "Test Tablet (BATCH-001)")

# Handles the operation described by the function name.
    def test_low_stock_property(self):
        self.medicine.stock = 5
        self.assertTrue(self.medicine.is_low_stock)

# Handles the operation described by the function name.
    def test_expiring_soon(self):
        self.medicine.expiry_date = date.today() + timedelta(days=10)
        self.assertTrue(self.medicine.is_expiring_soon())

# Handles the operation described by the function name.
    def test_dashboard_loads(self):
        self.client.login(username="tester", password="TestPass123!")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

# Handles the operation described by the function name.
    def test_medicine_list_loads(self):
        response = self.client.get(reverse("medicine_list"))
        self.assertEqual(response.status_code, 200)
