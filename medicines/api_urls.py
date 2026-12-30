from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Category, Supplier, Medicine, Sale, Prescription, PurchaseOrder, StockAlert
from .serializers import (
    CategorySerializer, SupplierSerializer, MedicineSerializer, SaleSerializer,
    PrescriptionSerializer, PurchaseOrderSerializer, StockAlertSerializer,
)

# Data structure or application component.
class ReadWriteViewSet(ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]

# Data structure or application component.
class CategoryViewSet(ReadWriteViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

# Data structure or application component.
class SupplierViewSet(ReadWriteViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer

# Data structure or application component.
class MedicineViewSet(ReadWriteViewSet):
    queryset = Medicine.objects.select_related("supplier", "category_ref").all()
    serializer_class = MedicineSerializer

# Data structure or application component.
class SaleViewSet(ReadWriteViewSet):
    queryset = Sale.objects.prefetch_related("items").all()
    serializer_class = SaleSerializer

# Data structure or application component.
class PrescriptionViewSet(ReadWriteViewSet):
    queryset = Prescription.objects.prefetch_related("items").all()
    serializer_class = PrescriptionSerializer

# Data structure or application component.
class PurchaseOrderViewSet(ReadWriteViewSet):
    queryset = PurchaseOrder.objects.prefetch_related("items").all()
    serializer_class = PurchaseOrderSerializer

# Data structure or application component.
class StockAlertViewSet(ReadWriteViewSet):
    queryset = StockAlert.objects.all()
    serializer_class = StockAlertSerializer

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("suppliers", SupplierViewSet)
router.register("medicines", MedicineViewSet)
router.register("sales", SaleViewSet)
router.register("prescriptions", PrescriptionViewSet)
router.register("purchase-orders", PurchaseOrderViewSet)
router.register("alerts", StockAlertViewSet)

urlpatterns = router.urls
