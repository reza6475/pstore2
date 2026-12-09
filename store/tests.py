from django.test import TestCase
import json

# from urllib3.contrib.emscripten import response

from .models import product, order, orderitem, User, payment
from django.urls import reverse
from unittest.mock import patch
from requests.exceptions import Timeout
from django.conf import settings
import requests

class CartApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )
        # تمام تست های این کلاس یا کاربر وارد شده انجام می شوند
        self.client.force_login(self.user)

    def test_create_order_successfully(self):
        # 1. آماده‌سازی
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=5,
            description="Test description"
        )

        cart_data = [
            {
                "product_id": product_obj.id,
                "quantity": 2
            }
        ]

        # 2. اجرای عملیات
        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        # 3. بررسی نتیجه
        self.assertEqual(response.status_code, 201)
        self.assertEqual(order.objects.count(), 1)
        self.assertEqual(orderitem.objects.count(), 1)

        created_order = order.objects.get()
        created_orderitem = orderitem.objects.get()
        updated_product = product.objects.get(id=product_obj.id)

        self.assertEqual(created_order.total_price, 20000)
        self.assertEqual(created_orderitem.quantity, 2)
        self.assertEqual(created_orderitem.unit_price, 10000)
        self.assertEqual(updated_product.stock, 3)

    def test_create_order_with_insufficient_stock(self):
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=5,
            description="Test description"
        )

        cart_data = [
            {
                "product_id": product_obj.id,
                "quantity": 6
            }
        ]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(order.objects.count(), 0)
        self.assertEqual(orderitem.objects.count(), 0)

        product_obj.refresh_from_db()
        self.assertEqual(product_obj.stock, 5)

    def test_create_order_with_invalid_product_id(self):
        cart_data = [
            {
                "product_id": "abc",
                "quantity": 2
            }
        ]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_create_order_with_zero_quantity(self):
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=5,
            description="Test description"
        )

        cart_data = [
            {
                "product_id": product_obj.id,
                "quantity": 0
            }
        ]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_create_order_with_invalid_quantity_type(self):
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=5,
            description="Test description"
        )

        cart_data = [
            {
                "product_id": product_obj.id,
                "quantity": "2"
            }
        ]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_create_order_with_empty_cart(self):
        cart_data = []

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_create_order_with_product_not_found(self):
        cart_data = [
            {
                "product_id": 9999,
                "quantity": 2
            }
        ]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_create_order_without_product_id(self):
        cart_data = [{
            "quantity": 2
        }]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_create_order_without_quantity(self):
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=5,
            description="Test description"
        )

        cart_data = [
            {
                "product_id": product_obj.id,
            }
        ]

        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_cart_api_with_get_request(self):
        response = self.client.get(
            "/api/cart/"
        )

        self.assertEqual(response.status_code, 405)

    def test_cart_api_with_invalid_json(self):
        response = self.client.post(
            "/api/cart/",
            data='{"product_id": 1, "quantity": 2',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

# تست سفارش کاربر بدون ورود به سیستم
    def test_guest_checkout_requires_authentication(self):
        self.client.logout()
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=5,
            description="Test description"
        )

        cart_data = [
            {
                "product_id": product_obj.id,
                "quantity":2,
            }
        ]
        response = self.client.post(
            "/api/cart/",
            data=json.dumps(cart_data),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 401)
        # بررسی کد پاسخ JSON
        self.assertEqual(response.json()["code"], "AUTH_REQUIRED")

        # بررسی عدم ایجاد سفارش
        self.assertEqual(order.objects.count(), 0)

        # بررسی عدم ایجاد پرداخت
        self.assertEqual(payment.objects.count(), 0)

        # بررسی عدم ایجاد آیتم سفارش
        self.assertEqual(orderitem.objects.count(), 0)

        # بررسی عدم کاهش موجودی
        product_obj.refresh_from_db()
        self.assertEqual(product_obj.stock, 5)


    def test_cancel_order_by_customer(self):
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=3,
            description="Test description"
        )

        new_order= order.objects.create(
           total_price=20000,
           user=self.user,
           status="pending"
       )

        new_orderitem=orderitem.objects.create(
            quantity=2,
            unit_price=10000,
            order=new_order,
            product=product_obj
        )

        new_payment=payment.objects.create(
            amount=new_order.total_price,
            authority=None,
            order=new_order,
            status="pending"
        )

        response = self.client.post(
            reverse("cancel_order", kwargs={"order_id": new_order.id})
        )


        product_obj.refresh_from_db()
        self.assertEqual(product_obj.stock, 5)

        new_order.refresh_from_db()
        self.assertEqual(new_order.status, "cancelled")
        self.assertEqual(new_order.cancelled_by, "customer")
        self.assertEqual(response.status_code, 302)
        

    def test_cancel_order_by_admin(self):
        product_obj = product.objects.create(
            name="Test Product",
            slug="test-product",
            price=10000,
            stock=3,
            description="Test description"
        )

        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="processing"
        )

        new_orderitem = orderitem.objects.create(
            quantity=2,
            unit_price=10000,
            order=new_order,
            product=product_obj
        )

        new_payment = payment.objects.create(
            amount=new_order.total_price,
            authority=None,
            order=new_order,
            status="paid"
        )

        new_order.processing_to_cancelled()
        new_order.save()

        product_obj.refresh_from_db()
        self.assertEqual(product_obj.stock, 5)

        new_order.refresh_from_db()
        self.assertEqual(new_order.status, "cancelled")
        self.assertEqual(new_order.cancelled_by, "admin")

    def test_payment_verify_successfully(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
    )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="TEST-AUTHORITY"
    )
        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "ref_id":123456789
                }
            }

            response = self.client.get(
                reverse("payment_callback"),
                {
                    "Authority": new_payment.authority,
                    "Status": "OK"
                }
            )
        new_payment.refresh_from_db()

        self.assertEqual(new_payment.status, "paid")
        self.assertEqual(new_payment.ref_id, 123456789)

        new_order.refresh_from_db()

        self.assertEqual(new_order.status, "processing")

        self.assertRedirects(
            response,
            reverse("order_details", kwargs={"order_id": new_order.id})
        )

    def test_payment_verify_failed(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )


        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="TEST-AUTHORITY"
        )


        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 105,
                    # "ref_id": 123456789
                }
            }

            response = self.client.get(
                reverse("payment_callback"),
                {
                    "Authority": new_payment.authority,
                    "Status": "OK"
                }
            )
        new_payment.refresh_from_db()

        self.assertEqual(new_payment.status, "failed")

        new_order.refresh_from_db()

        self.assertEqual(new_order.status, "pending")

        self.assertRedirects(
            response,
            "/myorders/")



    def test_payment_callback_with_nok_status(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="TEST-AUTHORITY"
        )

        response = self.client.get(
            reverse("payment_callback"),
            {
                "Authority": new_payment.authority,
                "Status": "NOK"
            }
        )
        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status, "failed")

        self.assertTrue(payment.objects.filter(order=new_order,status="pending").exists())
# برای اینکه مطمئن شویم رکورد پرداخت جدید ساخته شده است وما دو رکورد خواهیم داشت یکی با وضعیتfaile و یکی با وضعیت pending
        self.assertEqual(
            payment.objects.filter(order=new_order).count(),
            2
        )

        self.assertRedirects(
            response,
            reverse("my_orders")
        )

    def test_payment_verify_connection_error(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="TEST-AUTHORITY"
        )
# شبیه سازی قطع ارتباط زرین پال
        with patch(
                "store.views.requests.post",
                side_effect=Timeout
        ):
            response = self.client.get(
                reverse("payment_callback"),
                {
                    "Authority": new_payment.authority,
                    "Status": "OK"
                }
            )
        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status,"pending")

        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id}),
            fetch_redirect_response=False
        )


    def test_start_payment_successfully(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority=None
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "authority": "TEST-AUTHORITY-123"
                }
            }

            response = self.client.post(
                   reverse("start_payment",kwargs={"order_id":new_order.id}),
                  )

        new_payment.refresh_from_db()

        self.assertEqual(
            new_payment.authority,
            "TEST-AUTHORITY-123"
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            response["Location"],
            f"{settings.ZARINPAL_STARTPAY_URL}TEST-AUTHORITY-123"
        )



    def test_start_payment_unsuccessfully(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority=None
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 103,
                    # "authority": "TEST-AUTHORITY-123"
                }
            }

            response = self.client.post(
                   reverse("start_payment",kwargs={"order_id":new_order.id}),
                  )
# عدم ذخیره سازی authority
#         new_payment.refresh_from_db()
#         self.assertIsNone(new_payment.authority)

        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id}),
            fetch_redirect_response=False
        )

    def test_start_payment_unsuccessfully_without_authority(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority=None
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                }
            }

            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )


        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id}),
            fetch_redirect_response=False
        )

    def test_start_payment_with_inquiry_paid(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "status":"PAID"
                }
            }

            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

            new_payment.refresh_from_db()
            self.assertEqual(new_payment.status,"paid")

            new_order.refresh_from_db()
            self.assertEqual(new_order.status,"processing")
# چون payment_verify بعد از تایید موفق کاربر را به صفحه جزئیات سفارش می فرستد
            self.assertRedirects(
                response,
                reverse("order_details", kwargs={"order_id": new_order.id})
            )

    def test_start_payment_with_inquiry_verified(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "status": "VERIFIED"
                }
            }
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status, "paid")

        new_order.refresh_from_db()
        self.assertEqual(new_order.status, "processing")

        self.assertRedirects(
            response,
            reverse("my_orders")
        )



    def test_start_payment_with_inquiry_inbank(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "status": "IN_BANK"
                }
            }
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status, "pending")

        new_order.refresh_from_db()
        self.assertEqual(new_order.status, "pending")

        self.assertRedirects(
            response,
            reverse("my_orders")
        )



    def test_start_payment_with_inquiry_failed(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "status": "FAILED"
                }
            }
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status, "failed")

        new_order.refresh_from_db()
        self.assertEqual(new_order.status, "pending")

        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id})
        )



    def test_start_payment_with_inquiry_reverseed(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 100,
                    "status": "REVERSED"
                }
            }
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status, "failed")

        new_order.refresh_from_db()
        self.assertEqual(new_order.status, "pending")

        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id})
        )


    def test_start_payment_with_inquiry_notequal_cod100(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch("store.views.requests.post") as mock_post:
            mock_post.return_value.json.return_value = {
                "data": {
                    "code": 101,
                }
            }
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()
        self.assertEqual(new_payment.status, "pending")



        self.assertRedirects(
            response,
            reverse("my_orders")
        )

    def test_start_payment_inquiry_connection_error(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch(
                "store.views.requests.post",
                side_effect=requests.ConnectionError
        ):
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()

        self.assertEqual(new_payment.status, "pending")
        self.assertEqual(
            payment.objects.filter(order=new_order).count(),
            1
        )

        self.assertRedirects(
            response,
            reverse("my_orders")
        )


    def test_start_payment_inquiry_invalid_json(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
            authority="test_authority_123"
        )

        with patch(
                "store.views.requests.post") as mock_post:
                mock_post.return_value.json.side_effect=ValueError

                response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}))


        new_payment.refresh_from_db()

        self.assertEqual(new_payment.status, "pending")
        self.assertEqual(
            payment.objects.filter(order=new_order).count(),
            1
        )

        self.assertRedirects(
            response,
            reverse("my_orders")
        )



    def test_start_payment_with_another_users_order(self):
        another_user = User.objects.create_user(
            username="another_user",
            password="testpassword123"
        )

        new_order = order.objects.create(
            total_price=20000,
            user=another_user,
            status="pending"
        )

        response = self.client.post(
            reverse(
                "start_payment",
                kwargs={"order_id": new_order.id}
            )
        )

        self.assertEqual(response.status_code, 404)


    def test_start_payment_with_order_cancelled(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="cancelled"
        )

        response= self.client.post(
            reverse(
                "start_payment",
                kwargs={"order_id": new_order.id}
            )
        )

        self.assertRedirects(
            response,
            reverse("my_orders")
        )

    def test_start_payment_connection_error(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
        )

        with patch(
                "store.views.requests.post",
                side_effect=requests.ConnectionError
        ):
            response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}),
            )

        new_payment.refresh_from_db()

        self.assertEqual(new_payment.status, "pending")
        self.assertEqual(
            payment.objects.filter(order=new_order).count(),
            1
        )

        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id})
        )


    def test_start_payment_invalid_json(self):
        new_order = order.objects.create(
            total_price=20000,
            user=self.user,
            status="pending"
        )

        new_payment = payment.objects.create(
            order=new_order,
            amount=new_order.total_price,
            status="pending",
        )

        with patch(
                "store.views.requests.post") as mock_post:
                mock_post.return_value.json.side_effect=ValueError

                response = self.client.post(
                reverse("start_payment", kwargs={"order_id": new_order.id}))


        new_payment.refresh_from_db()

        self.assertEqual(new_payment.status, "pending")
        self.assertEqual(
            payment.objects.filter(order=new_order).count(),
            1
        )

        self.assertRedirects(
            response,
            reverse("start_payment", kwargs={"order_id": new_order.id})
        )



    def test_cancel_order_by_another_user(self):
        another_user=User.objects.create_user(
            username="another_user",
            password="testpassword"
        )

        new_order = order.objects.create(
            total_price=20000,
            user=another_user,
            status="pending"
        )

        response=self.client.post(
            reverse("cancel_order",kwargs={"order_id": new_order.id})
        )

        self.assertEqual(response.status_code, 404)










class register_login_user(TestCase):
    # تست ورود کاربر تعریف شده به سیستم
    def test_ok_login(self):
        user_data = {
            "username": "123",
            "password": "123",
        }

        User.objects.create_user(
            username="123",
            password="123"
        )

        response = self.client.post(
            "/login/",
            data=user_data,
        )
        # بررسی ریدایرکت صحیح به صفحه اول
        self.assertRedirects(response, "/")
        # بررسی احراز هویت کاربر
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_with_wrong_password(self):
        User.objects.create_user(
            username="123",
            password="123"
        )

        response = self.client.post(
            "/login/",
            data={
                "username": "123",
                "password": "wrong-password"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, "نام کاربری یا رمز عبور اشتباه است")

    def test_login_with_unknown_username(self):
        response = self.client.post(
            "/login/",
            data={
                "username": "no_user",
                "password": "no_password"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout(self):
        User.objects.create_user(
            username="123",
            password="123",
        )

        # ایجاد ورود کاربر
        # تضمین می کند تست logout فقط زمانی ادامه پیدا می کند که لاگین موفق داشته باشیم

        self.assertTrue(
           self.client.login(
            username="123",
            password="123",
            )
        )

        response = self.client.post("/logout/")

        self.assertEqual(response.status_code, 302)
        self.assertFalse(response.wsgi_request.user.is_authenticated)


    def test_register_ok(self):
        response=self.client.post(
            "/register/",
            data={
                "username":"123",
                "password":"123",
                "email":"123@info.com",
                "confirmpassword":"123",
            }
        )
        #  کد زیر هم کد ریدایرکت را بررسی می کند و هم مقصد آن را
        self.assertRedirects(response, "/")
        # بررسی ایچاد و وجود کاربر 123 در دیتابیس
        self.assertTrue(
            User.objects.filter(username="123").exists()
        )

    def test_register_repeat_user(self):
        User.objects.create_user(
            username="123",
            password="123",
        )
        response = self.client.post(
            "/register/",
            data={
                "username": "123",
                "password": "123",
                "email": "123@info.com",
                "confirmpassword": "123",
            }
        )

        self.assertEqual(response.status_code, 200)
        # بررسی اینکه تعداد کاربران با نام کاربری 123 فقط 1 باشد
        self.assertEqual(
            User.objects.filter(username="123").count(),1
        )
        self.assertContains(response, "نام کاربری تکراری")

    def test_register_wrong_confirm_password(self):

        response = self.client.post(
            "/register/",
            data={
                "username": "123",
                "password": "123",
                "email": "123@info.com",
                "confirmpassword": "456",
            }
        )

        self.assertEqual(response.status_code, 200)
        # بررسی اینکه تعداد کاربران با نام کاربری 123 فقط 1 باشد
        self.assertFalse(
            User.objects.filter(username="123").exists()
        )
        self.assertContains(response, "عدم تطابق رمز عبور")



    def test_login_redirects_to_next_url(self):
        user_data = {
            "username": "123",
            "password": "123",
        }

        User.objects.create_user(
            username="123",
            password="123"
        )

        response = self.client.post(
            "/login/?next=/cart/",
            data=user_data,
        )

        # self.assertEqual(response.status_code,302)
        self.assertRedirects(
            response,
            "/cart/",
        )

        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_register_redirects_to_next_url(self):
        response = self.client.post(
            "/register/?next=/cart/",
            data={
                "username": "123",
                "password": "123",
                "email": "123@info.com",
                "confirmpassword": "123",
            }
        )

        self.assertRedirects(response, "/cart/")

        self.assertTrue(response.wsgi_request.user.is_authenticated)

        self.assertTrue(
            User.objects.filter(username="123").exists()
        )
