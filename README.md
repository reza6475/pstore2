# PStore2 — Django Online Shop

A Django-based online shopping application built with Python, JavaScript, HTML, and CSS.

The project implements a complete shopping workflow, including product browsing, a browser-based shopping cart, user authentication, order creation, inventory validation, payment processing through the ZarinPal gateway, and Django Admin customization.

## Features

- **Product management:** Store product information, prices, stock quantities, descriptions, and images.
- **Shopping cart:** Manage cart data in the browser using `localStorage`.
- **Checkout:** Submit cart contents to Django for server-side validation and order creation.
- **Inventory validation:** Validate product availability and stock quantities before creating an order.
- **Order management:** Store orders and their associated order items in the database.
- **User accounts:** Support user registration, login, and logout.
- **Order status management:** Manage order lifecycle and cancellation using Django FSM.
- **Payment workflow:** Integrate the ZarinPal payment gateway, including payment requests, inquiries, callbacks, and verification.
- **Payment status management:** Track pending, successful, and failed payments.
- **Django Admin:** Manage application data through the administrative interface, including customized order management and Jalali date support.
- **User feedback:** Display application messages and relevant validation errors.
- **Environment configuration:** Load sensitive settings and environment-specific values from a `.env` file.
- **Database support:** Support SQLite as the default database and MySQL as an alternative.
- **Static and media files:** Separate application static assets from uploaded product images.


## Screenshots

### Storefront

![Home Page](docs/screenshots/home.PNG)

![Product Details](docs/screenshots/product_detail.PNG)

![Shopping Cart](docs/screenshots/cart.PNG)

![My Orders](docs/screenshots/my-orders.PNG)

![Order Details](docs/screenshots/order-detail.PNG)

### Django Admin

![Order Management](docs/screenshots/admin-orders.PNG)

![Order Details in Admin](docs/screenshots/admin-orders-detail.PNG)




## Technology Stack

- Python
- Django
- JavaScript
- HTML5
- CSS3
- SQLite
- MySQL
- ZarinPal Payment Gateway
- Pillow
- python-dotenv
- requests
- django-jalali-suite
- django-fsm-2
- mysqlclient

Exact dependency versions are listed in `requirements.txt`.

## Project Structure

```text
pstore2/
├── config/
│   ├── settings.py
│   └── ...
├── store/
│   ├── migrations/
│   ├── static/
│   │   └── store/
│   ├── templates/
│   │   └── store/
│   ├── tests.py
│   ├── views.py
│   ├── models.py
│   └── ...
├── static/
│   ├── css/
│   ├── img/
│   └── js/
├── templates/
│   ├── djang_fsm/
│   └── base.html
├── media/
│   └── products/
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

The structure above is a high-level overview. Some application files and directories may differ in the current repository.

## Requirements

- Python compatible with the versions specified by the project's dependencies
- pip
- Git (optional, for cloning the repository)
- MySQL Server and the required database driver (only when using MySQL)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/reza6475/pstore2.git
cd pstore2
```

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root, next to `manage.py`, using `.env.example` as a reference.

For a local development environment using SQLite:

```dotenv
DJANGO_ENV=development
DJANGO_SECRET_KEY=your-own-random-secret-key
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_ENGINE=sqlite

ZARINPAL_MERCHANT_ID=
ZARINPAL_SANDBOX=True
```

Generate a unique secret key for your environment. Do not use the example placeholder as the actual secret key, and never commit the real `.env` file.

### 5. Apply database migrations

```powershell
python manage.py migrate
```

### 6. Create an administrator account

```powershell
python manage.py createsuperuser
```

Follow the prompts to create the account.

### 7. Start the development server

```powershell
python manage.py runserver
```

Open the local development address shown in the terminal, usually:

http://127.0.0.1:8000/

## Environment Variables

The application loads environment-specific configuration from the `.env` file.

| Variable | Purpose |
|---|---|
| `DJANGO_ENV` | Selects the environment: `development` or `production` |
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated list of allowed host names |
| `DB_ENGINE` | Selects the database backend: `sqlite` or `mysql` |
| `DB_NAME` | MySQL database name |
| `DB_USER` | MySQL username |
| `DB_PASSWORD` | MySQL password |
| `DB_HOST` | MySQL server host; defaults to `localhost` |
| `DB_PORT` | MySQL server port; defaults to `3306` |
| `ZARINPAL_MERCHANT_ID` | ZarinPal merchant identifier |
| `ZARINPAL_SANDBOX` | Enables or disables ZarinPal sandbox mode |

`DEBUG` is determined automatically from `DJANGO_ENV`. It is enabled in development and disabled in production.

MySQL-specific variables are required only when `DB_ENGINE=mysql` is selected.

## Database

The project supports two database backends:

- **SQLite:** The default database, suitable for local development.
- **MySQL:** An alternative database backend configurable through environment variables.

To use SQLite:

```dotenv
DB_ENGINE=sqlite
```

To use MySQL:

```dotenv
DB_ENGINE=mysql
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=3306
```

Create the MySQL database and configure its credentials before running migrations.

Database migrations are managed through Django's migration system.

To apply migrations:

```powershell
python manage.py migrate
```

## Payment Integration

The application integrates with the ZarinPal payment gateway.

The payment workflow includes:

- Creating payment requests.
- Redirecting users to the payment gateway.
- Handling payment callbacks.
- Inquiring about existing payment authorities.
- Verifying payment results.
- Updating payment and order statuses.

ZarinPal sandbox and production endpoints can be selected through the `ZARINPAL_SANDBOX` environment variable.

For local development and testing, sandbox mode should be enabled:

```dotenv
ZARINPAL_SANDBOX=True
```

A valid merchant identifier must be configured to use the payment gateway.

## Running Tests

Run the project's automated test suite with:

```powershell
python manage.py test
```

The test suite covers important application workflows, including:

- Cart and checkout operations.
- Inventory and stock validation.
- User authentication and authorization.
- Order ownership and cancellation.
- Payment requests and payment verification.
- Payment callbacks and inquiry scenarios.
- Error handling and invalid responses.

The project test suite has been successfully executed against both SQLite and MySQL.

## Static and Media Files

- `static/` contains application static assets, such as CSS and JavaScript.
- `media/products/` contains uploaded product images.
- `STATIC_ROOT` defines the destination for collected static files when preparing for deployment.
- `MEDIA_ROOT` defines the location of uploaded media files.

For deployment preparation, Django provides the following command:

```powershell
python manage.py collectstatic
```

This command is not required for ordinary local development.

## Security Notes

- Keep `.env` and other secret-bearing files out of version control.
- Use a unique, randomly generated `DJANGO_SECRET_KEY` for each environment.
- Set `DJANGO_ENV=production` before production deployment. This automatically disables Django debug mode.
- Configure appropriate allowed hosts for the production environment.
- Configure HTTPS, secure cookies, and a production email backend before deployment.
- Validate important checkout data on the server rather than trusting browser-submitted values.
- Never expose payment credentials or other sensitive configuration values in source control.

## Project Status

PStore2 is being developed as a portfolio-quality Django online shop.

The core shopping workflow, account functionality, order management, payment integration, administrative features, database configuration, and automated tests have been implemented.

The application supports SQLite and MySQL and includes a ZarinPal payment integration with sandbox and production endpoint configuration.

Documentation and final portfolio preparation are ongoing. Production deployment has not yet been completed.

## License

No license has been specified yet. All rights reserved unless a license is added to the repository.
