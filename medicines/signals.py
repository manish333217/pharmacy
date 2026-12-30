from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Medicine
from .utils import refresh_stock_alerts


@receiver(post_save, sender=Medicine)
# Handles the operation described by the function name.
def update_medicine_alerts(sender, instance, **kwargs):
    refresh_stock_alerts()
