from django.core.cache import cache
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from store.models import product

@receiver(post_save, sender=product)
def clear_products_cache_on_save(sender, **kwargs):
    cache.delete('products_api_data')


@receiver(post_delete, sender=product)
def clear_products_cache_on_delete(sender, **kwargs):
    cache.delete('products_api_data')