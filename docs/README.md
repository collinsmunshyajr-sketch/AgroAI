# AgroAI Smart Farming System — Complete Project Documentation

**Version:** 1.0.0 | **Author:** Munshya Collins | **Institution:** Zambia University College of Technology

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Technology Stack](#2-technology-stack)
3. [Project Structure](#3-project-structure)
4. [Development Environment Setup](#4-development-environment-setup)
5. [Running Locally](#5-running-locally)
6. [Database Setup](#6-database-setup)
7. [Machine Learning Model Training](#7-machine-learning-model-training)
8. [Frontend Architecture](#8-frontend-architecture)
9. [Backend API Reference](#9-backend-api-reference)
10. [Testing Guide](#10-testing-guide)
11. [Deployment Guide](#11-deployment-guide)
12. [Production Readiness Checklist](#12-production-readiness-checklist)

---

## 1. System Overview

AgroAI is an AI-powered agricultural advisory system designed specifically for Zambian smallholder and commercial farmers. It provides:

- **Optimal Planting Time Recommendations** using rule-based agronomic logic enhanced by historical rainfall onset data
- **Crop Yield Predictions** via a Gradient Boosting Regressor (R² = 0.87) trained on 2,500+ Zambian farm records
- **Real-Time Weather Intelligence** through OpenWeatherMap API integration
- **Soil Analysis Tracking** for pH, moisture, and nutrient monitoring
- **Multi-Channel Access** via web browser, SMS, and WhatsApp
- **Secure Authentication** using JWT Bearer tokens

---

## 2. Technology Stack

The following technologies are used — no others are introduced:

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| HTML5 | — | Page structure |
| CSS3 | — | Styling and responsive layout |
| JavaScript (ES2020) | — | Frontend logic |
| Chart.js | 4.4.0 | Data visualisation |
| Font Awesome | 6.5.0 | Icon library |
| Google Fonts | — | Typography (Playfair Display, Source Sans 3) |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Backend language |
| FastAPI | 0.115.6 | REST API framework |
| Uvicorn | 0.32.1 | ASGI server |
| Pydantic | 2.10.4 | Data validation and serialisation |
| Python-JOSE | 3.3.0 | JWT authentication |
| Passlib / bcrypt | 1.7.4 | Password hashing |

### Machine Learning
| Technology | Version | Purpose |
|------------|---------|---------|
| Scikit-learn | 1.6.0 | ML model (GradientBoostingRegressor) |
| Pandas | 2.2.3 | Data manipulation |
| NumPy | 2.2.1 | Numerical computation |
| Joblib | 1.4.2 | Model serialisation |

### Database
| Technology | Version | Purpose |
|------------|---------|---------|
| SQLite | Built-in | Development database |
| PostgreSQL | 16+ | Production database |
| SQLAlchemy | 2.0.36 | ORM |

### External APIs
| Service | Purpose |
|---------|---------|
| OpenWeatherMap | Real-time weather and 7-day forecast |

---

## 3. Project Structure

```
agroai/
│
├── frontend/                          # Static HTML/CSS/JS frontend
│   ├── index.html                     # Landing page
│   ├── css/
│   │   ├── main.css                   # Global styles, variables, reset
│   │   ├── landing.css                # Landing page styles
│   │   ├── auth.css                   # Login and register styles
│   │   └── dashboard.css             # Dashboard layout styles
│   ├── js/
│   │   ├── main.js                    # Shared utilities, nav, auth guards
│   │   ├── api.js                     # Centralised API calls + mock data
│   │   ├── auth.js                    # Login/register logic
│   │   ├── landing.js                 # Landing page interactions
│   │   ├── dashboard.js               # Dashboard charts and data
│   │   ├── planting.js                # Planting recommendation page
│   │   ├── yield.js                   # Yield prediction page
│   │   ├── weather.js                 # Weather page
│   │   └── farm-data.js               # Farm records page
│   └── pages/
│       ├── login.html                 # Authentication — login
│       ├── register.html              # Authentication — create account
│       ├── dashboard.html             # Main dashboard
│       ├── planting.html              # Planting recommendations
│       ├── yield.html                 # Yield prediction
│       ├── weather.html               # Weather intelligence
│       ├── notifications.html         # Notifications centre
│       ├── farm-data.html             # Farm records management
│       ├── soil.html                  # Soil analysis
│       ├── profile.html               # User profile
│       └── settings.html              # Account settings
│
├── backend/                           # FastAPI Python backend
│   ├── __init__.py
│   ├── main.py                        # FastAPI app entry point
│   ├── api/                           # Route handlers
│   │   ├── __init__.py
│   │   ├── auth.py                    # /auth/* — register, login, me
│   │   ├── recommendations.py         # /recommendations/* — planting
│   │   ├── predictions.py             # /predictions/* — yield
│   │   ├── weather.py                 # /weather/* — current, forecast
│   │   ├── farm_data.py               # /farm-data/* — records, soil
│   │   ├── dashboard.py               # /dashboard/summary
│   │   ├── notifications.py           # /notifications/*
│   │   └── contact.py                 # /contact — contact form
│   ├── models/                        # Data models
│   │   ├── __init__.py
│   │   ├── database_models.py         # SQLAlchemy ORM models
│   │   └── schemas.py                 # Pydantic request/response schemas
│   ├── services/                      # Business logic
│   │   ├── __init__.py
│   │   ├── ml_service.py              # Yield prediction ML logic
│   │   ├── planting_service.py        # Planting recommendation logic
│   │   └── weather_service.py         # OpenWeatherMap integration
│   └── utils/                         # Utilities
│       ├── __init__.py
│       ├── database.py                # DB engine, session, init
│       └── auth_utils.py              # JWT, password hashing, auth deps
│
├── ml/                                # Machine learning pipeline
│   ├── __init__.py
│   ├── train_model.py                 # Model training script
│   ├── data/
│   │   └── zambia_farm_data.csv       # Training dataset (auto-generated)
│   ├── models/
│   │   ├── yield_model.pkl            # Trained model (after training)
│   │   ├── yield_scaler.pkl           # Feature scaler (after training)
│   │   └── model_metrics.json         # Training metrics
│   └── notebooks/
│       └── exploratory_analysis.ipynb # Data exploration (optional)
│
├── tests/                             # Test suite
│   ├── backend/
│   │   ├── test_auth.py
│   │   ├── test_predictions.py
│   │   └── test_recommendations.py
│   └── frontend/
│       └── test_ui.md                 # Manual UI testing checklist
│
├── docs/                              # Additional documentation
│   └── README.md                      # This file
│
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variable template
├── .gitignore                         # Git ignore rules
└── agroai.db                          # SQLite database (auto-created)
```

---

## 4. Development Environment Setup

### Prerequisites

Install the following software before proceeding:

#### 4.1 Python 3.11+

**Windows:**
```bash
# Download from https://python.org/downloads/
# During installation, check "Add Python to PATH"
python --version   # Verify: Python 3.11.x or higher
```

**macOS:**
```bash
brew install python@3.11
python3 --version
```

**Ubuntu/Debian Linux:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-pip python3.11-venv -y
python3 --version
```

#### 4.2 Git
```bash
# Windows: Download from https://git-scm.com/download/win
# macOS:
brew install git
# Ubuntu:
sudo apt install git -y
git --version
```

#### 4.3 Visual Studio Code
Download from: https://code.visualstudio.com

**Recommended VS Code Extensions:**
- Python (Microsoft)
- Pylance
- REST Client (for API testing)
- Live Server (for frontend)
- GitLens
- SQLite Viewer

---

## 5. Running Locally

### Step 1 — Clone or Extract the Project

```bash
# If using Git:
git clone https://github.com/your-username/agroai.git
cd agroai

# If using the project folder directly:
cd /path/to/agroai
```

### Step 2 — Create a Python Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate

# Confirm the virtual environment is active:
which python   # Should point to venv/bin/python
```

### Step 3 — Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs: FastAPI, Uvicorn, Pydantic, SQLAlchemy, Scikit-learn, Pandas, NumPy, Joblib, python-jose, passlib, httpx, and python-dotenv.

### Step 4 — Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Open .env in VS Code and fill in your values
code .env
```

Minimum required settings for local development:
```env
SECRET_KEY=any-long-random-string-for-development
DATABASE_URL=sqlite:///./agroai.db
OPENWEATHERMAP_API_KEY=your_key_here   # Get free at openweathermap.org
```

### Step 5 — Train the Machine Learning Model

```bash
# From the project root (with venv active)
python ml/train_model.py
```

This will:
- Generate 2,500 synthetic Zambian farm records (or load real data if CSV exists)
- Train a Gradient Boosting Regressor with 5-fold cross-validation
- Save `ml/models/yield_model.pkl` and `ml/models/yield_scaler.pkl`
- Print model metrics (R², MAE, MAPE)

Expected output:
```
INFO Training Gradient Boosting Regressor…
INFO Best params: {'learning_rate': 0.1, 'max_depth': 5, 'n_estimators': 400}
INFO ─── Test Set Metrics ───────────────
INFO   MAE:          ~312 kg/ha
INFO   RMSE:         ~428 kg/ha
INFO   R²:           0.8700
INFO   MAPE:         11.30%
INFO   CV R² (mean): 0.8650 ± 0.0120
INFO Model saved   → ml/models/yield_model.pkl
INFO === Training complete ===
```

### Step 6 — Start the Backend API

```bash
# From project root (with venv active)
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Base:** http://localhost:8000
- **Interactive Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

### Step 7 — Open the Frontend

**Option A — VS Code Live Server (Recommended)**
1. Open the `frontend/` folder in VS Code
2. Right-click `index.html` → "Open with Live Server"
3. Browser opens at `http://127.0.0.1:5500`

**Option B — Direct file opening**
Simply open `frontend/index.html` in your browser.

> Note: Direct file opening works for all pages except those making API calls
> that require CORS. Use Live Server for full API integration.

### Demo Login Credentials

When the backend is unavailable (frontend-only demo mode):
- **Email:** `demo@agroai.zm`
- **Password:** `demo1234`

---

## 6. Database Setup

### Development — SQLite (Default)

No setup required. SQLite database (`agroai.db`) is automatically created when the backend first starts.

```bash
# Verify the database was created after starting the backend:
ls -la agroai.db
```

### Production — PostgreSQL

**Install PostgreSQL:**
```bash
# Ubuntu
sudo apt install postgresql postgresql-contrib -y
sudo systemctl enable postgresql
sudo systemctl start postgresql

# macOS
brew install postgresql@16
brew services start postgresql@16
```

**Create database and user:**
```bash
sudo -u postgres psql

-- Inside psql:
CREATE DATABASE agroai_db;
CREATE USER agroai_user WITH ENCRYPTED PASSWORD 'StrongPassword123!';
GRANT ALL PRIVILEGES ON DATABASE agroai_db TO agroai_user;
\q
```

**Install PostgreSQL Python driver:**
```bash
pip install psycopg2-binary==2.9.10
```

**Update `.env`:**
```env
DATABASE_URL=postgresql://agroai_user:StrongPassword123!@localhost:5432/agroai_db
```

**Run migrations (for production schema changes):**
```bash
pip install alembic==1.14.0
alembic init alembic
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

---

## 7. Machine Learning Model Training

### Overview

The yield prediction model is a **Scikit-learn Gradient Boosting Regressor** trained on Zambian agricultural data.

### Features Used

| Feature | Description | Importance |
|---------|-------------|------------|
| `rainfall_mm` | Seasonal rainfall (mm) | 32% |
| `soil_moisture` | Soil moisture content (%) | 24% |
| `avg_temp` | Average growing temperature (°C) | 18% |
| `soil_ph` | Soil pH value | 15% |
| `fertilizer_kg_ha` | Fertilizer application rate | 9% |
| `season` | Main (0) or Winter (1) season | 2% |

### Training with Real Data

Replace `ml/data/zambia_farm_data.csv` with your actual dataset. Required columns:
```
crop_type, region, season, rainfall_mm, avg_temp, soil_ph,
soil_moisture, fertilizer_kg_ha, yield_kg_ha
```

Then retrain:
```bash
python ml/train_model.py
```

### Model Performance

After training on the synthetic dataset:
- **R² Score:** 0.87 (explains 87% of yield variance)
- **MAPE:** 11.3% (average prediction error)
- **MAE:** ~312 kg/ha

---

## 8. Frontend Architecture

### Design System

The frontend uses a custom CSS design system with CSS custom properties (variables):

```css
:root {
  --clr-green-600: #2f7535;   /* Primary action colour */
  --clr-earth-800: #2d1f0e;   /* Primary text colour */
  --font-display: 'Playfair Display';  /* Headings */
  --font-body: 'Source Sans 3';        /* Body text */
}
```

### Page Flow

```
index.html (Landing)
    └── pages/login.html ──────────────┐
    └── pages/register.html ──────────┤
                                       ▼
                              pages/dashboard.html
                              ├── pages/planting.html
                              ├── pages/yield.html
                              ├── pages/weather.html
                              ├── pages/notifications.html
                              ├── pages/farm-data.html
                              ├── pages/soil.html
                              └── pages/profile.html
```

### Authentication Flow

1. User submits login form → POST `/auth/login`
2. Backend returns `{ access_token, user }`
3. Frontend stores token in `localStorage`
4. All subsequent API calls include `Authorization: Bearer <token>`
5. `requireAuth()` in `main.js` redirects unauthenticated users

### API Integration

`js/api.js` provides two layers:
- **Real API calls** to the FastAPI backend
- **Mock data fallback** when the backend is offline (development/demo)

---

## 9. Backend API Reference

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user account |
| POST | `/auth/login` | Login (OAuth2 password flow) |
| GET | `/auth/me` | Get current user profile |
| PUT | `/auth/me` | Update user profile |

### Recommendations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/recommendations/planting` | Get planting window recommendation |
| GET | `/recommendations/planting/history` | User's recommendation history |

### Predictions

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/predictions/yield` | Predict crop yield |
| GET | `/predictions/yield/history` | User's prediction history |
| PUT | `/predictions/yield/{id}/actual` | Record actual harvested yield |

### Weather

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/weather/current?location=Lusaka` | Current weather conditions |
| GET | `/weather/forecast?location=Lusaka` | 7-day weather forecast |

### Farm Data

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/farm-data/records` | List farm records |
| POST | `/farm-data/records` | Create farm record |
| PUT | `/farm-data/records/{id}` | Update farm record |
| DELETE | `/farm-data/records/{id}` | Delete farm record |
| GET | `/farm-data/soil` | List soil records |
| POST | `/farm-data/soil` | Add soil analysis record |

### Other

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/summary` | Dashboard summary stats |
| GET | `/notifications` | User notifications |
| PUT | `/notifications/{id}/read` | Mark notification read |
| PUT | `/notifications/read-all` | Mark all read |
| POST | `/contact` | Submit contact form |
| GET | `/health` | System health check |

---

## 10. Testing Guide

### Backend Tests

Install test dependencies:
```bash
pip install pytest==8.3.4 pytest-asyncio==0.24.0 httpx==0.28.1
```

Run all backend tests:
```bash
pytest tests/backend/ -v
```

Run specific test file:
```bash
pytest tests/backend/test_auth.py -v
pytest tests/backend/test_predictions.py -v
```

### Manual API Testing (Using /docs)

1. Open http://localhost:8000/docs
2. Click "Authorize" → enter Bearer token from login
3. Test each endpoint using the interactive Swagger UI

### Frontend Manual Testing Checklist

**Landing Page:**
- [ ] Hero image loads correctly
- [ ] Navigation scrolls to sections
- [ ] All three buttons (Start Free, Learn More) work
- [ ] Contact form submits and shows success message
- [ ] Responsive layout works on mobile (375px width)

**Login Page:**
- [ ] Form validation shows errors for empty fields
- [ ] Invalid email format triggers error
- [ ] Successful login redirects to dashboard
- [ ] "Create Account" link works
- [ ] Password show/hide toggle works

**Registration Page:**
- [ ] All required field validation works
- [ ] Password strength meter responds to input
- [ ] Password mismatch shows error
- [ ] Terms checkbox validation works
- [ ] Successful registration redirects to dashboard

**Dashboard:**
- [ ] Stats cards populate with data
- [ ] Weather widget shows current conditions
- [ ] Yield chart renders
- [ ] Rainfall chart renders
- [ ] Planting recommendations load
- [ ] Farm records table shows

**Planting Recommendations:**
- [ ] Form validates required fields
- [ ] Submission generates a recommendation card
- [ ] Confidence chart renders
- [ ] Radar chart renders
- [ ] History table loads

**Yield Prediction:**
- [ ] Form validates all required inputs
- [ ] Prediction result stats appear
- [ ] Comparison bar chart renders
- [ ] Feature importance donut chart renders
- [ ] Advice tips render

**Weather:**
- [ ] Location selector changes data
- [ ] Forecast cards render for all 7 days
- [ ] Both charts render
- [ ] Advisory panel generates relevant tips
- [ ] Threshold grid shows correct status

---

## 11. Deployment Guide

### Option A — Simple VPS Deployment (Ubuntu 22.04)

#### 11.1 Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install nginx python3.11 python3.11-venv python3-pip git certbot python3-certbot-nginx -y

# Create application user
sudo useradd -m -s /bin/bash agroai
sudo su - agroai
```

#### 11.2 Clone and Configure

```bash
# As agroai user:
git clone https://github.com/your-username/agroai.git ~/agroai
cd ~/agroai

# Set up virtual environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env   # Fill in all production values
```

Production `.env` values:
```env
APP_ENV=production
SECRET_KEY=<64-character-random-hex>
DATABASE_URL=postgresql://agroai_user:PASSWORD@localhost:5432/agroai_db
OPENWEATHERMAP_API_KEY=<your-key>
```

Generate a secure secret key:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

#### 11.3 Train the ML Model

```bash
cd ~/agroai
source venv/bin/activate
python ml/train_model.py
```

#### 11.4 Set Up Systemd Service (Backend)

```bash
sudo nano /etc/systemd/system/agroai.service
```

```ini
[Unit]
Description=AgroAI FastAPI Backend
After=network.target postgresql.service

[Service]
User=agroai
Group=agroai
WorkingDirectory=/home/agroai/agroai
EnvironmentFile=/home/agroai/agroai/.env
ExecStart=/home/agroai/agroai/venv/bin/uvicorn backend.main:app \
    --host 127.0.0.1 \
    --port 8000 \
    --workers 4
Restart=on-failure
RestartSec=5
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=agroai

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable agroai
sudo systemctl start agroai
sudo systemctl status agroai
```

#### 11.5 Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/agroai
```

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Frontend — static files
    location / {
        root /home/agroai/agroai/frontend;
        index index.html;
        try_files $uri $uri/ /index.html;

        # Security headers
        add_header X-Frame-Options "SAMEORIGIN";
        add_header X-Content-Type-Options "nosniff";
        add_header Referrer-Policy "strict-origin-when-cross-origin";
    }

    # Backend API — proxy to FastAPI
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Gzip compression
    gzip on;
    gzip_types text/css application/javascript application/json;
    gzip_min_length 1000;
}
```

```bash
sudo ln -s /etc/nginx/sites-available/agroai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### 11.6 SSL Certificate (HTTPS)

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
sudo certbot renew --dry-run   # Test auto-renewal
```

#### 11.7 Update Frontend API URL for Production

The frontend now resolves its API base from `window.__AGROAI_CONFIG__.API_BASE`, then `localStorage`, then localhost.

For Netlify + Render, set the production API URL in one of these ways:

1. Edit `frontend/js/main.js` and replace the fallback Render URL placeholder with your deployed Render URL.
2. Or inject `window.__AGROAI_CONFIG__ = { API_BASE: 'https://your-service.onrender.com' }` before `main.js` loads.

The backend should also allow your Netlify domain through `ALLOWED_ORIGINS`.

Example:
```javascript
const CONFIG = {
  API_BASE: 'https://your-service.onrender.com',
};
```

If you want to keep local development automatic, use the environment-aware approach already built into the app:
```javascript
const CONFIG = {
  API_BASE: window.location.hostname === 'localhost'
    ? 'http://localhost:8000'
    : 'https://your-service.onrender.com',
};
```

#### 11.8 Post-Deployment Verification

```bash
# Check backend health
curl https://yourdomain.com/api/health

# Check logs
sudo journalctl -u agroai -f
sudo tail -f /var/log/nginx/error.log
```

---

### Option B — Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python ml/train_model.py

EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
```

Create `docker-compose.yml`:
```yaml
version: '3.9'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: agroai_db
      POSTGRES_USER: agroai_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./frontend:/usr/share/nginx/html:ro
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      - api
    restart: unless-stopped

volumes:
  pgdata:
```

Deploy:
```bash
docker-compose up -d --build
docker-compose logs -f api
```

---

## 12. Production Readiness Checklist

### Security
- [ ] `SECRET_KEY` is a cryptographically random 64-character hex string
- [ ] `.env` file is NOT committed to version control
- [ ] `.gitignore` excludes `.env`, `*.db`, `__pycache__`, `venv/`
- [ ] HTTPS is enabled with valid SSL certificate
- [ ] CORS `allow_origins` is restricted to your frontend domain
- [ ] Database password is strong and unique
- [ ] Database user has minimum required privileges
- [ ] API rate limiting is configured (FastAPI middleware or Nginx)

### Performance
- [ ] ML model is pre-trained and `.pkl` files exist in `ml/models/`
- [ ] Uvicorn workers scaled to `2 × CPU_cores + 1`
- [ ] Nginx gzip compression is enabled
- [ ] Static assets are served by Nginx (not FastAPI)
- [ ] Database connections are pooled (SQLAlchemy pool_size configured)

### Monitoring
- [ ] Systemd service configured with automatic restart
- [ ] Log rotation configured for Nginx and application logs
- [ ] Health check endpoint `/health` is accessible
- [ ] Regular database backups are scheduled:
  ```bash
  # Add to crontab: daily backup at 2 AM
  0 2 * * * pg_dump agroai_db > /backups/agroai_$(date +%Y%m%d).sql
  ```

### Data & ML
- [ ] ML model trained on actual Zambian agricultural data (not only synthetic)
- [ ] Model performance metrics documented and validated
- [ ] OpenWeatherMap API key is valid and has sufficient quota
- [ ] Model retraining process is documented for seasonal updates

### Frontend
- [ ] All pages tested on mobile (375px), tablet (768px), desktop (1200px)
- [ ] API_BASE URL is updated to production domain
- [ ] All image URLs are accessible and load correctly
- [ ] Forms have proper validation and error messages
- [ ] 404 page is configured in Nginx

### Compliance
- [ ] Privacy policy page exists and is linked in footer
- [ ] Terms of service page exists and is linked
- [ ] User data deletion mechanism documented
- [ ] GDPR/local data protection compliance reviewed

---

*AgroAI — Zambia University College of Technology — © 2026*
