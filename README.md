# Online Railway Reservation API — Python (FastAPI)

Python/FastAPI equivalent of the .NET 8 Online Railway Reservation API.

## Stack

| .NET Equivalent | Python |
|---|---|
| ASP.NET Core 8 | FastAPI |
| Entity Framework Core | SQLAlchemy 2 |
| SQL Server | SQL Server via pyodbc |
| JWT Bearer | python-jose |
| BCrypt.Net | passlib[bcrypt] |
| SmtpClient | aiosmtplib |
| Swagger/OpenAPI | FastAPI built-in (/swagger) |

## Setup

```bash
cd railway_api

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Edit `.env` with your SQL Server connection string and SMTP credentials:

```
DATABASE_URL=mssql+pyodbc://SERVER/DATABASE?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes
JWT_KEY=ThisIsA32CharLongSecureJwtKey!!123456
...
```

## Run

```bash
python run.py
```

API docs available at: http://localhost:5122/swagger

## Project Structure

```
railway_api/
├── app/
│   ├── main.py               # App entry point (Program.cs equivalent)
│   ├── config.py             # Settings (appsettings.json equivalent)
│   ├── database.py           # SQLAlchemy engine + session
│   ├── dependencies.py       # DI wiring (AddScoped equivalent)
│   ├── models/               # SQLAlchemy ORM models
│   ├── schemas/              # Pydantic DTOs
│   ├── repositories/         # Data access layer
│   ├── services/             # Business logic layer
│   ├── routers/              # API controllers
│   └── middleware/           # Exception handling middleware
├── requirements.txt
├── .env
└── run.py
```

## API Endpoints

### Auth
- `POST /api/auth/register` — Register new passenger
- `POST /api/auth/login` — Login, returns JWT

### Admin (requires Admin JWT)
- `POST /api/admin/add-train`
- `PUT /api/admin/update-train/{train_number}`
- `DELETE /api/admin/delete-train/{train_number}`
- `GET /api/admin/all-trains`

### Passenger (requires Passenger JWT, except search/details)
- `POST /api/passenger/book-ticket`
- `POST /api/passenger/cancel`
- `GET /api/passenger/calculate-payment?pnr=...`
- `POST /api/passenger/pay?pnr=...`
- `GET /api/passenger/search?source=&destination=&travel_date=`
- `GET /api/passenger/reservations`
- `GET /api/passenger/details/{train_number}`
- `GET /api/passenger/all-trains`
