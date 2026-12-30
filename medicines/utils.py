from datetime import date, timedelta
from django.db import transaction
from django.db.models import F
from .models import Medicine, StockAlert


# Handles the operation described by the function name.
def refresh_stock_alerts():
    today = date.today()
    soon = today + timedelta(days=30)
    for medicine in Medicine.objects.all():
        conditions = [
            ("low_stock", medicine.stock <= medicine.reorder_level, f"{medicine.name} stock is {medicine.stock}; reorder level is {medicine.reorder_level}."),
            ("expired", medicine.expiry_date <= today, f"{medicine.name} batch {medicine.batch_number} expired on {medicine.expiry_date}."),
            ("expiry", today < medicine.expiry_date <= soon, f"{medicine.name} batch {medicine.batch_number} expires on {medicine.expiry_date}."),
        ]
        for alert_type, active, message in conditions:
            if active:
                StockAlert.objects.get_or_create(
                    medicine=medicine, alert_type=alert_type, is_resolved=False,
                    defaults={"message": message},
                )
            else:
                StockAlert.objects.filter(medicine=medicine, alert_type=alert_type, is_resolved=False).update(
                    is_resolved=True, resolved_at=date.today()
                )


@transaction.atomic
# Handles the operation described by the function name.
def reduce_stock(medicine_id, quantity):
    updated = Medicine.objects.filter(pk=medicine_id, stock__gte=quantity).update(stock=F("stock") - quantity)
    if not updated:
        raise ValueError("Insufficient stock for the selected medicine.")
    return Medicine.objects.get(pk=medicine_id)


@transaction.atomic
# Handles the operation described by the function name.
def increase_stock(medicine_id, quantity):
    Medicine.objects.filter(pk=medicine_id).update(stock=F("stock") + quantity)
    return Medicine.objects.get(pk=medicine_id)
