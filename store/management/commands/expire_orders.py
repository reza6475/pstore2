from django.core.management.base import BaseCommand
from store.models import order
from store.services import expire_pending_orders


class Command(BaseCommand):
    help = 'Expire unpaid orders'

    def handle(self, *args, **options):
        expire_pending_orders()