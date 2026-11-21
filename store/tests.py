from django.test import TestCase
import json
from .models import product, order, orderitem, User, payment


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
