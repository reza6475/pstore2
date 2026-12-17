from celery import shared_task
from store.services import expire_pending_orders


@shared_task
def expire_orders_task():
    expire_pending_orders()