# ShopDine: e-commerce site for products and restaurants
React (Vite) + Django REST Framework + MySQL. Orders are cash on delivery.

## 1. Database
    CREATE DATABASE shopdine CHARACTER SET utf8mb4;

## 2. Backend
    cd backend
    python -m venv venv
    venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    set DB_PASSWORD=yourpassword   # PowerShell: $env:DB_PASSWORD="..."  Mac/Linux: export DB_PASSWORD=...
    python manage.py makemigrations shop
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py shell -c "import seed"
    python manage.py runserver

## 3. Frontend (second terminal)
    cd frontend
    npm install
    npm run dev

Website: http://localhost:5173
Admin panel (add, edit, delete): http://127.0.0.1:8000/admin/

In the admin, leave "restaurant" empty for a shop product; choose one for a menu dish.

## API
POST /api/register/, POST /api/login/, GET /api/catalog/, GET and POST /api/orders/ (token required)
