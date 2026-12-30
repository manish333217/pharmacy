from django import forms
from .models import Category, Supplier, Medicine, Customer, Sale, Prescription, PurchaseOrder


# Data structure or application component.
class StyledModelForm(forms.ModelForm):
# Handles the operation described by the function name.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            current = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (current + " form-control").strip()
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = (current + " form-select").strip()


# Data structure or application component.
class CategoryForm(StyledModelForm):
# Data structure or application component.
    class Meta:
        model = Category
        fields = ["name", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


# Data structure or application component.
class SupplierForm(StyledModelForm):
# Data structure or application component.
    class Meta:
        model = Supplier
        fields = ["name", "company", "phone", "email", "address", "gst_number"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


# Data structure or application component.
class MedicineForm(StyledModelForm):
# Data structure or application component.
    class Meta:
        model = Medicine
        fields = [
            "name", "generic_name", "category", "category_ref", "manufacturer",
            "supplier", "price", "stock", "reorder_level", "expiry_date",
            "batch_number", "dosage", "description", "is_active",
        ]
        widgets = {
            "expiry_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }


# Data structure or application component.
class CustomerForm(StyledModelForm):
# Data structure or application component.
    class Meta:
        model = Customer
        fields = ["name", "phone", "email", "address"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


# Data structure or application component.
class SaleForm(StyledModelForm):
    medicine = forms.ModelChoiceField(queryset=Medicine.objects.none(), required=True)
    quantity = forms.IntegerField(min_value=1, initial=1)

# Data structure or application component.
    class Meta:
        model = Sale
        fields = ["invoice_number", "customer_name", "customer_phone", "payment_method", "payment_status"]

# Handles the operation described by the function name.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["medicine"].queryset = Medicine.objects.filter(is_active=True, stock__gt=0, expiry_date__gt=__import__("datetime").date.today())


# Data structure or application component.
class PrescriptionForm(StyledModelForm):
    medicine = forms.ModelChoiceField(queryset=Medicine.objects.none(), required=False)
    dosage = forms.CharField(max_length=50, required=False)
    frequency = forms.CharField(max_length=100, required=False)
    duration = forms.CharField(max_length=50, required=False)
    instructions = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), required=False)

# Data structure or application component.
    class Meta:
        model = Prescription
        fields = ["patient_name", "patient_age", "patient_gender", "doctor_name", "doctor_contact", "prescribed_date", "notes"]
        widgets = {"prescribed_date": forms.DateInput(attrs={"type": "date"}), "notes": forms.Textarea(attrs={"rows": 3})}

# Handles the operation described by the function name.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["medicine"].queryset = Medicine.objects.filter(is_active=True)


# Data structure or application component.
class PurchaseOrderForm(StyledModelForm):
    medicine = forms.ModelChoiceField(queryset=Medicine.objects.none(), required=True)
    quantity = forms.IntegerField(min_value=1, initial=1)
    unit_price = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0)

# Data structure or application component.
    class Meta:
        model = PurchaseOrder
        fields = ["order_number", "supplier", "status", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

# Handles the operation described by the function name.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["medicine"].queryset = Medicine.objects.filter(is_active=True)
