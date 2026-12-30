from django.apps import AppConfig


# Data structure or application component.
class MedicinesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "medicines"

# Handles the operation described by the function name.
    def ready(self):
        import medicines.signals
