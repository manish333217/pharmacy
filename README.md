# CarePoint – Pharmacy Management System

**Internship Task:** PY-HC-003  
**Project Type:** Pharmacy Management System  
**Framework:** Django 5.2.20  
**Programming Language:** Python 3.13.14  
**Database:** MySQL 8.0.46  
**Frontend:** HTML5, CSS3, Bootstrap and JavaScript

---

## 1. Project Overview

CarePoint is a web-based Pharmacy Management System developed using Python Django and MySQL.

The application helps pharmacies manage medicines, suppliers, customers, inventory, sales, invoices, prescriptions and purchase orders.

It provides a centralized dashboard to monitor pharmacy activities, stock availability and medicine expiry information.

## 2. Project Objectives

- Manage medicine information and stock.
- Maintain supplier and customer records.
- Track medicine sales and generate invoices.
- Manage prescriptions and prescribed medicines.
- Create and manage purchase orders.
- Monitor low-stock and expiry alerts.
- Generate stock and sales reports.
- Export stock reports in PDF and Excel formats.

## 3. Main Features

### Dashboard
- Total medicines overview.
- Today's sales summary.
- Low-stock summary.
- Expiring medicine summary.
- Recent sales information.

### Medicine Management
- Add, view, update and delete medicines.
- Maintain generic names and manufacturers.
- Manage medicine categories.
- Track medicine price and quantity.
- Maintain batch numbers and expiry dates.
- Manage active and inactive medicines.

### Supplier Management
- Add and manage suppliers.
- Store supplier company information.
- Maintain phone numbers and email addresses.
- Store supplier addresses and GST numbers.

### Category Management
- Create medicine categories.
- Maintain category descriptions.
- Organize medicines by category.

### Customer Management
- Register customers.
- Store customer contact information.
- Manage customer records.

### Sales and Invoice Management
- Create sales invoices.
- Select customers and medicines.
- Record quantities and payment methods.
- Maintain payment status.
- Automatically reduce medicine stock after a successful sale.
- Generate invoice PDF documents.

### Prescription Management
- Store patient information.
- Maintain doctor information.
- Record prescribed dates.
- Store medicine, dosage, frequency and duration.
- Maintain prescription instructions.

### Purchase Order Management
- Create purchase orders.
- Select suppliers and medicines.
- Record quantities and unit prices.
- Manage order status.
- Update medicine stock when an order is marked as received.

### Inventory Management
- View available medicine stock.
- Monitor total inventory value.
- Search and filter medicines.
- View batch and supplier information.
- Monitor stock received and stock sold.

### Stock and Expiry Alerts
- Identify low-stock medicines.
- Identify medicines nearing expiry.
- Identify expired medicines.
- Display inventory health information.

### Reports and Exports
- Stock reports.
- Sales reports.
- PDF stock report export.
- Excel stock report export.
- Invoice PDF generation.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Framework | Django 5.2.20 |
| Database | MySQL 8.0.46 |
| Frontend | HTML5, CSS3 |
| Styling | Bootstrap / Custom CSS |
| JavaScript | JavaScript |
| Database Integration | Django ORM |
| Excel Export | OpenPyXL |
| PDF Generation | ReportLab |
| Environment Variables | python-dotenv |

## 5. Project Folder Structure

```text
Pharmacy Management System/
│
├── manage.py
├── .env
├── .env.example
├── requirements.txt
│
├── pharmacy/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── medicines/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── utils.py
│
├── templates/
│   ├── base.html
│   ├── registration/
│   │   └── login.html
│   └── medicines/
│       ├── dashboard.html
│       ├── inventory.html
│       ├── medicine_list.html
│       ├── supplier_list.html
│       ├── category_list.html
│       ├── customer_list.html
│       ├── sales_list.html
│       ├── prescription_list.html
│       ├── purchase_order_list.html
│       ├── alerts.html
│       └── reports.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│
└── media/
```

## 6. Requirements

- Python 3.13.14
- Django 5.2.20
- MySQL Server 8.0.46
- MySQL Workbench (optional)
- Visual Studio Code (optional)
- Git

## 7. Installation and Setup

### Step 1: Open the project directory

Open Command Prompt in the project folder.

```cmd
cd "C:\Users\Manish kumar\OneDrive\Desktop\Pharmacy Management System"
```

### Step 2: Activate virtual environment

```cmd
venv\Scripts\activate
```

### Step 3: Install dependencies

```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Create MySQL database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE pharmacy_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### Step 5: Configure environment variables

Create a `.env` file in the main project directory.

Example:

```env
DJANGO_SECRET_KEY=your_generated_secret_key

MYSQL_DATABASE=pharmacy_db
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
```

Replace the example values with your actual private configuration.

Do not upload `.env` to GitHub or share database credentials.

### Step 6: Apply migrations

```cmd
python manage.py makemigrations
python manage.py migrate
```

### Step 7: Create administrator account

```cmd
python manage.py createsuperuser
```

### Step 8: Run the development server

```cmd
python manage.py runserver
```

## 8. Access the Application

**Main Application:**

http://127.0.0.1:8000/

**Login Page:**

http://127.0.0.1:8000/login/

**Django Administration:**

http://127.0.0.1:8000/admin/

**Inventory Page:**

http://127.0.0.1:8000/inventory/

## 9. Database Management

The application uses MySQL with Django ORM.

The main database entities include:

- Category
- Supplier
- Medicine
- Customer
- Sale
- SaleItem
- Prescription
- PrescriptionItem
- PurchaseOrder
- PurchaseOrderItem
- StockAlert

These models maintain relationships between medicines, suppliers, sales, customers, prescriptions and purchase orders.

## 10. Application Workflow

1. Administrator signs in to CarePoint.
2. Adds medicine categories and suppliers.
3. Adds medicine information and stock.
4. Registers customers.
5. Creates sales invoices.
6. Medicine stock is reduced after sales.
7. Creates prescriptions and records prescribed medicines.
8. Creates purchase orders.
9. Marks received purchase orders to update stock.
10. Monitors inventory and expiry alerts.
11. Generates reports and exports documents.

## 11. Testing

The application has been manually tested through its main management pages and workflows.

To run Django's automated test suite:

```cmd
python manage.py test
```

To check project configuration:

```cmd
python manage.py check
```

## 12. Security and Configuration

- Keep database credentials in `.env`.
- Never upload secret keys or database passwords to GitHub.
- Use a dedicated MySQL user with appropriate permissions in production.
- Set `DEBUG=False` before production deployment.
- Configure `ALLOWED_HOSTS` for the production domain.
- Use HTTPS in production.
- Maintain regular database backups.

## 13. Deployment

The project can be prepared for deployment on PythonAnywhere or another Django-compatible hosting platform.

Before deployment:

1. Configure production environment variables.
2. Configure production MySQL.
3. Set `DEBUG=False`.
4. Configure allowed hosts.
5. Run database migrations.
6. Collect static files.
7. Configure the WSGI application.
8. Test the deployed application.

Collect static files using:

```cmd
python manage.py collectstatic
```

## 14. Future Enhancements

- Automated email notifications.
- Advanced sales analytics.
- Multi-user role permissions.
- Barcode scanning.
- Advanced stock movement history.
- Supplier purchase analytics.

## 15. Conclusion

CarePoint Pharmacy Management System provides a centralized platform for managing pharmacy operations.

The application combines medicine management, inventory monitoring, supplier management, customer records, sales, invoices, prescriptions, purchase orders and reporting in one system.

The project demonstrates the practical use of Python, Django, MySQL, HTML, CSS and JavaScript to develop a real-world management application.

---

**Project Name:** CarePoint – Pharmacy Management System  
**Internship Task ID:** PY-HC-003  
**Framework:** Django  
**Database:** MySQL  
**Project Status:** Development and testing completed; deployment and final submission preparation pending.