# ============================================================
# CAREPOINT PHARMACY MANAGEMENT SYSTEM
# medicines/views.py
# ============================================================

from datetime import date, datetime, time, timedelta
from decimal import Decimal
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum, Count, F
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    CategoryForm,
    SupplierForm,
    MedicineForm,
    CustomerForm,
    SaleForm,
    PrescriptionForm,
    PurchaseOrderForm,
)

from .models import (
    Category,
    Supplier,
    Medicine,
    Customer,
    Sale,
    SaleItem,
    Prescription,
    PrescriptionItem,
    PurchaseOrder,
    PurchaseOrderItem,
    StockAlert,
)

from .utils import refresh_stock_alerts


# ============================================================
# DASHBOARD
# ============================================================

@login_required
def dashboard(request):

    today = timezone.localdate()
    expiry_limit = today + timedelta(days=30)

    # Calculate local day boundaries for India timezone
    start_of_day = timezone.make_aware(
        datetime.combine(today, time.min)
    )

    start_of_next_day = timezone.make_aware(
        datetime.combine(
            today + timedelta(days=1),
            time.min
        )
    )

    # Today's sales calculation
    today_sales = Sale.objects.filter(
        created_at__gte=start_of_day,
        created_at__lt=start_of_next_day
    ).aggregate(
        total=Sum("total_amount")
    )["total"] or Decimal("0.00")

    # Low-stock medicines
    low_stock = Medicine.objects.filter(
        stock__lte=F("reorder_level"),
        is_active=True
    )

    # Medicines expiring within 30 days
    expiring = Medicine.objects.filter(
        expiry_date__range=(today, expiry_limit),
        is_active=True
    )

    # Expired medicines
    expired = Medicine.objects.filter(
        expiry_date__lt=today,
        is_active=True
    )

    # Combined inventory alerts
    alert_medicines = (
        low_stock | expiring | expired
    ).distinct().order_by("expiry_date")[:8]

    # Recent sales
    recent_sales = Sale.objects.order_by(
        "-created_at"
    )[:8]

    context = {
        "total_medicines": Medicine.objects.filter(
            is_active=True
        ).count(),

        "today_sales": today_sales,

        "low_stock_count": low_stock.count(),

        "expiring_count": expiring.count(),

        "expired_count": expired.count(),

        "alert_medicines": alert_medicines,

        "expiring_medicines": expiring.order_by(
            "expiry_date"
        )[:8],

        "recent_sales": recent_sales,

        "sales": recent_sales,
    }

    return render(
        request,
        "medicines/dashboard.html",
        context
    )


# ============================================================
# MEDICINE MANAGEMENT
# ============================================================

def medicine_list(request):

    medicines = Medicine.objects.select_related(
        "supplier",
        "category_ref"
    )

    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()

    if q:
        medicines = medicines.filter(
            Q(name__icontains=q) |
            Q(generic_name__icontains=q) |
            Q(batch_number__icontains=q)
        )

    if category:
        medicines = medicines.filter(
            category=category
        )

    return render(
        request,
        "medicines/medicine_list.html",
        {
            "medicines": medicines,
            "categories": Medicine.CATEGORY_CHOICES,
        }
    )


def medicine_detail(request, pk):

    medicine = get_object_or_404(
        Medicine.objects.select_related(
            "supplier",
            "category_ref"
        ),
        pk=pk
    )

    return render(
        request,
        "medicines/medicine_detail.html",
        {"medicine": medicine}
    )


@login_required
def medicine_create(request):

    form = MedicineForm(request.POST or None)

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Medicine added successfully."
        )

        return redirect("medicine_list")

    return render(
        request,
        "medicines/medicine_form.html",
        {"form": form}
    )


@login_required
def medicine_update(request, pk):

    medicine = get_object_or_404(
        Medicine,
        pk=pk
    )

    form = MedicineForm(
        request.POST or None,
        instance=medicine
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Medicine updated successfully."
        )

        return redirect(
            "medicine_detail",
            pk=pk
        )

    return render(
        request,
        "medicines/medicine_form.html",
        {
            "form": form,
            "object": medicine,
        }
    )


@login_required
def medicine_delete(request, pk):

    medicine = get_object_or_404(
        Medicine,
        pk=pk
    )

    if request.method == "POST":

        medicine.delete()

        messages.success(
            request,
            "Medicine deleted."
        )

        return redirect("medicine_list")

    return render(
        request,
        "medicines/medicine_confirm_delete.html",
        {"medicine": medicine}
    )


# ============================================================
# COMMON LIST FUNCTION
# ============================================================

def _simple_list(
    request,
    model,
    template,
    search_fields,
    context_name="items"
):

    qs = model.objects.all()

    q = request.GET.get("q", "").strip()

    if q:

        condition = Q()

        for field in search_fields:

            condition |= Q(
                **{f"{field}__icontains": q}
            )

        qs = qs.filter(condition)

    return render(
        request,
        template,
        {
            context_name: qs,
            "items": qs,
        }
    )


# ============================================================
# SUPPLIER MANAGEMENT
# ============================================================

@login_required
def supplier_list(request):

    return _simple_list(
        request,
        Supplier,
        "medicines/supplier_list.html",
        ["name", "company", "phone"]
    )


@login_required
def supplier_create(request):

    form = SupplierForm(request.POST or None)

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Supplier added."
        )

        return redirect("supplier_list")

    return render(
        request,
        "medicines/supplier_form.html",
        {"form": form}
    )


@login_required
def supplier_update(request, pk):

    obj = get_object_or_404(
        Supplier,
        pk=pk
    )

    form = SupplierForm(
        request.POST or None,
        instance=obj
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Supplier updated."
        )

        return redirect("supplier_list")

    return render(
        request,
        "medicines/supplier_form.html",
        {
            "form": form,
            "object": obj,
        }
    )


# ============================================================
# CATEGORY MANAGEMENT
# ============================================================

@login_required
def category_list(request):

    return _simple_list(
        request,
        Category,
        "medicines/category_list.html",
        ["name", "description"]
    )


@login_required
def category_create(request):

    form = CategoryForm(request.POST or None)

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Category added."
        )

        return redirect("category_list")

    return render(
        request,
        "medicines/category_form.html",
        {"form": form}
    )


@login_required
def category_update(request, pk):

    obj = get_object_or_404(
        Category,
        pk=pk
    )

    form = CategoryForm(
        request.POST or None,
        instance=obj
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Category updated."
        )

        return redirect("category_list")

    return render(
        request,
        "medicines/category_form.html",
        {
            "form": form,
            "object": obj,
        }
    )


# ============================================================
# SALES MANAGEMENT
# ============================================================

@login_required
def sales_list(request):

    sales = Sale.objects.order_by(
        "-created_at"
    )

    q = request.GET.get("q", "").strip()

    if q:

        sales = sales.filter(
            Q(invoice_number__icontains=q) |
            Q(customer_name__icontains=q)
        )

    return render(
        request,
        "medicines/sales_list.html",
        {
            "sales": sales,
            "items": sales,
        }
    )


@login_required
@transaction.atomic
def sale_create(request):

    form = SaleForm(request.POST or None)

    if form.is_valid():

        medicine = form.cleaned_data["medicine"]
        quantity = form.cleaned_data["quantity"]

        if medicine.stock < quantity:

            form.add_error(
                "quantity",
                "Requested quantity exceeds available stock."
            )

        elif medicine.is_expired():

            form.add_error(
                "medicine",
                "Expired medicine cannot be sold."
            )

        else:

            sale = form.save(commit=False)

            sale.created_by = request.user

            if not sale.invoice_number:

                sale.invoice_number = (
                    f"INV-{timezone.now():%Y%m%d}-"
                    f"{uuid4().hex[:6].upper()}"
                )

            sale.total_amount = (
                medicine.price * quantity
            )

            sale.save()

            SaleItem.objects.create(
                sale=sale,
                medicine=medicine,
                quantity=quantity,
                price=medicine.price,
                total=sale.total_amount
            )

            medicine.stock -= quantity

            medicine.save(
                update_fields=[
                    "stock",
                    "updated_at"
                ]
            )

            messages.success(
                request,
                "Sale recorded and stock updated."
            )

            return redirect(
                "invoice_detail",
                pk=sale.pk
            )

    return render(
        request,
        "medicines/sale_form.html",
        {"form": form}
    )


@login_required
def invoice_detail(request, pk):

    sale = get_object_or_404(
        Sale.objects.prefetch_related(
            "items__medicine"
        ),
        pk=pk
    )

    return render(
        request,
        "medicines/invoice.html",
        {"sale": sale}
    )


# ============================================================
# PRESCRIPTION MANAGEMENT
# ============================================================

@login_required
def prescription_list(request):

    qs = Prescription.objects.all()

    q = request.GET.get("q", "").strip()

    if q:

        qs = qs.filter(
            Q(patient_name__icontains=q) |
            Q(doctor_name__icontains=q)
        )

    return render(
        request,
        "medicines/prescription_list.html",
        {
            "prescriptions": qs,
            "items": qs,
        }
    )


@login_required
def prescription_create(request):

    form = PrescriptionForm(
        request.POST or None
    )

    if form.is_valid():

        prescription = form.save(
            commit=False
        )

        prescription.created_by = request.user

        prescription.save()

        medicine = form.cleaned_data.get(
            "medicine"
        )

        if medicine and form.cleaned_data.get("dosage"):

            PrescriptionItem.objects.create(
                prescription=prescription,
                medicine=medicine,
                dosage=form.cleaned_data["dosage"],
                frequency=(
                    form.cleaned_data.get("frequency") or ""
                ),
                duration=(
                    form.cleaned_data.get("duration") or ""
                ),
                instructions=(
                    form.cleaned_data.get("instructions") or ""
                ),
            )

        messages.success(
            request,
            "Prescription saved."
        )

        return redirect(
            "prescription_detail",
            pk=prescription.pk
        )

    return render(
        request,
        "medicines/prescription_form.html",
        {"form": form}
    )


@login_required
def prescription_detail(request, pk):

    obj = get_object_or_404(
        Prescription.objects.prefetch_related(
            "items__medicine"
        ),
        pk=pk
    )

    return render(
        request,
        "medicines/prescription_detail.html",
        {"prescription": obj}
    )


# ============================================================
# PURCHASE ORDER MANAGEMENT
# ============================================================

@login_required
def purchase_order_list(request):

    qs = PurchaseOrder.objects.select_related(
        "supplier"
    )

    q = request.GET.get("q", "").strip()

    if q:

        qs = qs.filter(
            Q(order_number__icontains=q) |
            Q(supplier__name__icontains=q)
        )

    return render(
        request,
        "medicines/purchase_order_list.html",
        {"items": qs}
    )


@login_required
@transaction.atomic
def purchase_order_create(request):

    form = PurchaseOrderForm(
        request.POST or None
    )

    if form.is_valid():

        medicine = form.cleaned_data["medicine"]
        quantity = form.cleaned_data["quantity"]
        unit_price = form.cleaned_data["unit_price"]

        order = form.save(commit=False)

        order.created_by = request.user

        if not order.order_number:

            order.order_number = (
                f"PO-{timezone.now():%Y%m%d}-"
                f"{uuid4().hex[:6].upper()}"
            )

        order.total_amount = (
            unit_price * quantity
        )

        order.save()

        PurchaseOrderItem.objects.create(
            purchase_order=order,
            medicine=medicine,
            quantity=quantity,
            unit_price=unit_price,
            total=unit_price * quantity,
        )

        messages.success(
            request,
            "Purchase order created."
        )

        return redirect(
            "purchase_order_detail",
            pk=order.pk
        )

    return render(
        request,
        "medicines/purchase_order_form.html",
        {"form": form}
    )


@login_required
def purchase_order_detail(request, pk):

    order = get_object_or_404(
        PurchaseOrder.objects.select_related(
            "supplier"
        ).prefetch_related(
            "items__medicine"
        ),
        pk=pk
    )

    return render(
        request,
        "medicines/purchase_order_detail.html",
        {
            "item": order,
            "order": order,
            "purchase_order": order,
        }
    )


@login_required
@require_POST
@transaction.atomic
def purchase_order_receive(request, pk):

    order = get_object_or_404(
        PurchaseOrder,
        pk=pk
    )

    if order.status != "received":

        for line in order.items.all():

            Medicine.objects.filter(
                pk=line.medicine_id
            ).update(
                stock=F("stock") + line.quantity
            )

        order.status = "received"

        order.received_date = timezone.localdate()

        order.save(
            update_fields=[
                "status",
                "received_date",
                "updated_at",
            ]
        )

        messages.success(
            request,
            "Purchase order received and inventory updated."
        )

    return redirect(
        "purchase_order_detail",
        pk=pk
    )


# ============================================================
# STOCK AND EXPIRY ALERTS
# ============================================================

@login_required
def alerts(request):

    refresh_stock_alerts()

    today = timezone.localdate()

    expiring = Medicine.objects.filter(
        expiry_date__range=(
            today,
            today + timedelta(days=30)
        ),
        is_active=True
    )

    expired = Medicine.objects.filter(
        expiry_date__lt=today,
        is_active=True
    )

    low = Medicine.objects.filter(
        stock__lte=F("reorder_level"),
        is_active=True
    )

    alert_medicines = (
        low | expiring | expired
    ).distinct().order_by("expiry_date")

    return render(
        request,
        "medicines/alerts.html",
        {
            "alert_medicines": alert_medicines,
            "low_stock_count": low.count(),
            "expiring_count": expiring.count(),
            "expired_count": expired.count(),
        }
    )


# ============================================================
# INVENTORY MANAGEMENT
# ============================================================

@login_required
def inventory(request):

    today = timezone.localdate()

    expiry_limit = today + timedelta(days=30)

    active_medicines = Medicine.objects.filter(
        is_active=True
    ).select_related(
        "supplier",
        "category_ref"
    )

    # Inventory summary

    summary = active_medicines.aggregate(
        total_units=Sum("stock")
    )

    total_units = summary["total_units"] or 0

    total_medicines = active_medicines.count()

    # Total stock value

    total_stock_value = sum(
        (
            medicine.price * medicine.stock
            for medicine in active_medicines
        ),
        Decimal("0.00"),
    )

    # Stock alerts

    low_stock_count = active_medicines.filter(
        stock__lte=F("reorder_level")
    ).count()

    out_of_stock_count = active_medicines.filter(
        stock=0
    ).count()

    expiring_count = active_medicines.filter(
        expiry_date__gte=today,
        expiry_date__lte=expiry_limit,
    ).count()

    expired_count = active_medicines.filter(
        expiry_date__lt=today
    ).count()

    # Search and filters

    medicines = active_medicines

    query = request.GET.get(
        "q",
        ""
    ).strip()

    selected_status = request.GET.get(
        "status",
        ""
    ).strip()

    if query:

        medicines = medicines.filter(
            Q(name__icontains=query)
            | Q(generic_name__icontains=query)
            | Q(batch_number__icontains=query)
            | Q(supplier__name__icontains=query)
            | Q(supplier__company__icontains=query)
        )

    if selected_status == "low":

        medicines = medicines.filter(
            stock__lte=F("reorder_level")
        )

    elif selected_status == "out":

        medicines = medicines.filter(
            stock=0
        )

    elif selected_status == "expiring":

        medicines = medicines.filter(
            expiry_date__gte=today,
            expiry_date__lte=expiry_limit,
        )

    elif selected_status == "expired":

        medicines = medicines.filter(
            expiry_date__lt=today
        )

    # Medicine rows and stock value

    medicine_rows = []

    for medicine in medicines.order_by(
        "name",
        "expiry_date"
    ):

        medicine_rows.append({
            "medicine": medicine,
            "stock_value": (
                medicine.price * medicine.stock
            ),
        })

    # Recent received purchase orders

    recent_received = (
        PurchaseOrderItem.objects
        .filter(
            purchase_order__status="received"
        )
        .select_related(
            "medicine",
            "purchase_order",
            "purchase_order__supplier"
        )
        .order_by(
            "-purchase_order__received_date",
            "-created_at"
        )[:5]
    )

    # Recent sales

    recent_sales = (
        SaleItem.objects
        .select_related(
            "medicine",
            "sale"
        )
        .order_by(
            "-sale__created_at"
        )[:5]
    )

    context = {
        "medicine_rows": medicine_rows,

        "query": query,

        "selected_status": selected_status,

        "today": today,

        "expiry_limit": expiry_limit,

        "total_medicines": total_medicines,

        "total_units": total_units,

        "total_stock_value": total_stock_value,

        "low_stock_count": low_stock_count,

        "out_of_stock_count": out_of_stock_count,

        "expiring_count": expiring_count,

        "expired_count": expired_count,

        "recent_received": recent_received,

        "recent_sales": recent_sales,
    }

    return render(
        request,
        "medicines/inventory.html",
        context
    )


# ============================================================
# REPORTS
# ============================================================

@login_required
def reports(request):

    return render(
        request,
        "medicines/reports.html"
    )


@login_required
def stock_report(request):

    medicines = Medicine.objects.select_related(
        "supplier"
    ).order_by("name")

    total_value = sum(
        (
            medicine.price * medicine.stock
            for medicine in medicines
        ),
        Decimal("0.00")
    )

    return render(
        request,
        "medicines/stock_report.html",
        {
            "medicines": medicines,
            "total_value": total_value,
        }
    )


@login_required
def sales_report(request):

    sales = Sale.objects.order_by(
        "-created_at"
    )

    total_sales = sales.aggregate(
        total=Sum("total_amount")
    )["total"] or Decimal("0.00")

    return render(
        request,
        "medicines/sales_report.html",
        {
            "sales": sales,
            "total_sales": total_sales,
            "sale_count": sales.count(),
        }
    )


# ============================================================
# CUSTOMER MANAGEMENT
# ============================================================

@login_required
def customer_list(request):

    return _simple_list(
        request,
        Customer,
        "medicines/customer_list.html",
        ["name", "phone", "email"]
    )


@login_required
def customer_create(request):

    form = CustomerForm(
        request.POST or None
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Customer added."
        )

        return redirect("customer_list")

    return render(
        request,
        "medicines/customer_form.html",
        {"form": form}
    )


@login_required
def customer_update(request, pk):

    obj = get_object_or_404(
        Customer,
        pk=pk
    )

    form = CustomerForm(
        request.POST or None,
        instance=obj
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Customer updated."
        )

        return redirect("customer_list")

    return render(
        request,
        "medicines/customer_form.html",
        {
            "form": form,
            "object": obj,
        }
    )


# ============================================================
# EXCEL STOCK EXPORT
# ============================================================

@login_required
def export_stock_excel(request):

    from openpyxl import Workbook

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Stock Report"

    sheet.append([
        "Medicine",
        "Batch",
        "Supplier",
        "Stock",
        "Unit Price",
        "Expiry"
    ])

    medicines = Medicine.objects.select_related(
        "supplier"
    ).all()

    for medicine in medicines:

        sheet.append([
            medicine.name,
            medicine.batch_number,
            medicine.supplier.name,
            medicine.stock,
            float(medicine.price),
            medicine.expiry_date.isoformat(),
        ])

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="pharmacy-stock-report.xlsx"'
    )

    workbook.save(response)

    return response


# ============================================================
# PDF STOCK EXPORT
# ============================================================

@login_required
def export_stock_pdf(request):

    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="pharmacy-stock-report.pdf"'
    )

    pdf = canvas.Canvas(
        response,
        pagesize=A4
    )

    width, height = A4

    y = height - 45

    pdf.setFont(
        "Helvetica-Bold",
        16
    )

    pdf.drawString(
        40,
        y,
        "Pharmacy Stock Report"
    )

    y -= 30

    pdf.setFont(
        "Helvetica",
        9
    )

    medicines = Medicine.objects.select_related(
        "supplier"
    ).all()

    for medicine in medicines:

        line = (
            f"{medicine.name[:28]} | "
            f"{medicine.batch_number} | "
            f"Stock: {medicine.stock} | "
            f"Rs. {medicine.price} | "
            f"Exp: {medicine.expiry_date}"
        )

        pdf.drawString(
            40,
            y,
            line
        )

        y -= 16

        if y < 45:

            pdf.showPage()

            y = height - 45

            pdf.setFont(
                "Helvetica",
                9
            )

    pdf.save()

    return response