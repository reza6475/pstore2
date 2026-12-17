from django.db import models
from django.contrib.auth.models import User
from django_fsm import FSMField, transition
from django.utils import timezone




class product(models.Model):
    name = models.CharField(max_length=200, verbose_name="نام محصول")
    slug = models.SlugField(max_length=200, unique=True)
    price = models.PositiveIntegerField(verbose_name="قیمت واحد")
    stock = models.PositiveIntegerField(verbose_name="موجودی")
    # image=models.CharField(max_length=255)
    image = models.ImageField(upload_to='products/')
    isnew = models.BooleanField(default=False)
    isoffer = models.BooleanField(default=False)
    description = models.TextField()

    def __str__(self):
        return f"({self.name} )"



class OrderStatus(models.TextChoices):
    PENDING = 'pending', 'در انتظار پرداخت'
    PROCESSING = 'processing', 'در حال پردازش'
    SHIPPED = 'shipped', 'ارسال شده'
    DELIVERED = 'delivered', 'تحویل داده شده'
    CANCELLED = 'cancelled', 'لغو شده'


class order(models.Model):
    class CancellationActor(models.TextChoices):
        CUSTOMER = "customer", "لغو توسط مشتری"
        ADMIN = "admin", "لغو توسط مدیر"
        SYSTEM ="system","لغو سیستمی"
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان سفارش")
    total_price = models.PositiveIntegerField(verbose_name="جمع کل")
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    # status = models.CharField(
    #     'وضعیت سفارش',
    #     max_length=20,
    #     choices=OrderStatus.choices,
    #     default=OrderStatus.PENDING
    # )
    status = FSMField(
        'وضعیت سفارش',
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING
    )

    cancelled_by = models.CharField(
        max_length=10,
        choices=CancellationActor.choices,
        null=True,
        blank=True,
        verbose_name="لغو توسط "
    )

    expire=models.DateTimeField(null=True,blank=True)


    def __str__(self):
        return f"سفارش شماره {self.id}"

    @transition(
        field=status,
        source="pending",
        target="processing",
        custom={"admin": True,
                "label": "در حال پردازش"
                },

       conditions = [lambda self: self.payments.filter(status='paid').exists()]
    )
    def start_processing(self):
       pass

    @transition(
        field=status,
        source="processing",
        target="shipped",
        custom={"admin": True,
                "label": "ارسال سفارش"
                }
        )
    def processing_to_shipped(self):
        pass

    @transition(
        field=status,
        source="shipped",
        target="delivered",
        custom={"admin": True,
                "label": "تحویل سفارش"
                }
    )
    def shipped_to_delivered(self):
        pass

    @transition(
       field=status,
       source="pending",
       target="cancelled",
        custom={"admin": False,
                "label": "لغو سفارش توسط کاربر"
                },
       conditions=[
          lambda self: self.payments.filter(status="pending").exists(),
          lambda self: not self.payments.filter(status="paid").exists(),
          ]
    )
    def cancel_order(self):
        self.cancelled_by = "customer"
        self.restore_stock()

    @transition(
        field=status,
        source="processing",
        target="cancelled",
        custom={
                "admin": True,
                "label": "لغو سفارش توسط مدیر"
                },

        conditions=[lambda self: self.payments.filter(status='paid').exists()]
    )
    def processing_to_cancelled(self):
        self.cancelled_by = "admin"
        self.restore_stock()

    def restore_stock(self):
        order_items = orderitem.objects.filter(order=self).select_related("product")

        for item in order_items:
            item.product.stock += item.quantity
            item.product.save(update_fields=["stock"])

    @transition(
        field=status,
        source='pending',
        target='cancelled',
        custom={

            "label": "لغو سیستمی"
        },
        conditions=[
            lambda self: (
                    self.expire <= timezone.now()
                    and not self.payments.filter(status='paid').exists()
            )
        ]
    )
    def expire_order(self):
        self.cancelled_by = 'system'
        self.restore_stock()



class orderitem(models.Model):
    order = models.ForeignKey(
        order,
        on_delete=models.CASCADE,
        verbose_name="شماره سفارش"
    )

    product = models.ForeignKey(
        product,
        on_delete=models.PROTECT,
        verbose_name="نام محصول"
    )

    quantity = models.PositiveIntegerField(verbose_name="تعداد سفارش")

    unit_price = models.PositiveIntegerField(verbose_name="قیمت واحد")

    def __str__(self):
        return f"({self.product.name})"


class payment(models.Model):
    order = models.ForeignKey(
        order,
        on_delete=models.CASCADE,
        related_name="payments"
    )
    amount = models.PositiveIntegerField()
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    authority = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    ref_id = models.PositiveBigIntegerField(
        null=True,
        blank=True
    )
