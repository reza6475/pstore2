# from .import models ===>     models.order.objects.all()

from store.models import order
from django.db import transaction
from django.utils import timezone
def expire_pending_orders():

    orders = order.objects.filter(
    status='pending',
    expire__lte=timezone.now()
  ).exclude(
    payments__status='paid'
  )
    for item in orders:
      with transaction.atomic():
        item.expire_order()
        item.save()