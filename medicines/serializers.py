from rest_framework import serializers
from .models import Category, Supplier, Medicine, Sale, SaleItem, Prescription, PrescriptionItem, PurchaseOrder, PurchaseOrderItem, StockAlert


# Data structure or application component.
class CategorySerializer(serializers.ModelSerializer):
# Data structure or application component.
    class Meta:
        model = Category
        fields = "__all__"


# Data structure or application component.
class SupplierSerializer(serializers.ModelSerializer):
# Data structure or application component.
    class Meta:
        model = Supplier
        fields = "__all__"


# Data structure or application component.
class MedicineSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

# Data structure or application component.
    class Meta:
        model = Medicine
        fields = "__all__"


# Data structure or application component.
class SaleItemSerializer(serializers.ModelSerializer):
# Data structure or application component.
    class Meta:
        model = SaleItem
        fields = "__all__"


# Data structure or application component.
class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True, read_only=True)

# Data structure or application component.
    class Meta:
        model = Sale
        fields = "__all__"


# Data structure or application component.
class PrescriptionItemSerializer(serializers.ModelSerializer):
# Data structure or application component.
    class Meta:
        model = PrescriptionItem
        fields = "__all__"


# Data structure or application component.
class PrescriptionSerializer(serializers.ModelSerializer):
    items = PrescriptionItemSerializer(many=True, read_only=True)

# Data structure or application component.
    class Meta:
        model = Prescription
        fields = "__all__"


# Data structure or application component.
class PurchaseOrderItemSerializer(serializers.ModelSerializer):
# Data structure or application component.
    class Meta:
        model = PurchaseOrderItem
        fields = "__all__"


# Data structure or application component.
class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, read_only=True)

# Data structure or application component.
    class Meta:
        model = PurchaseOrder
        fields = "__all__"


# Data structure or application component.
class StockAlertSerializer(serializers.ModelSerializer):
# Data structure or application component.
    class Meta:
        model = StockAlert
        fields = "__all__"
