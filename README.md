# FoodShare – Full Stack Food Donation Platform

FoodShare connects food donors with NGOs to reduce food waste and help communities access meals.

## Features
- Register and log in as a food donor or NGO
- Passwords stored as secure hashes
- Donors can publish food donations
- Everyone can browse available donations
- NGO accounts can request available donations
- Donation status updates after a request
- Responsive React frontend
- Flask REST API and SQLite database

## Tech stack
- Frontend: React, Vite, CSS
- Backend: Python, Flask, Flask-SQLAlchemy
- Database: SQLite
- API: REST, JSON

## Requirements
- Python 3.10+
- Node.js 18+
- VS Code (recommended)

## Run on Windows

### 1. Start the backend
Open a terminal in the project folder:

```powershell
cd backend
py -m venv venv
.\venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

The API runs at `http://localhost:5000`.

If `py` is not recognized, use `python` instead.

### 2. Start the frontend
Open a **second terminal** in VS Code:

```powershell
cd frontend
npm install
npm run dev
```

Open the local address shown by Vite (usually `http://localhost:5173`).

Keep both terminals running while using the app. The SQLite database is created automatically in `backend/foodshare.db`.

## GitHub upload

Create a new empty repository on GitHub named `FoodShare-FullStack`. Do not add a README on GitHub if you already have this one.

In the VS Code terminal, from the main `FoodShare-FullStack` folder:

```bash
git init
git add .
git commit -m "Initial FoodShare full stack project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/FoodShare-FullStack.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. If Git asks you to sign in, complete the browser authentication.

## Notes
- This is a student portfolio/demo project, not a production food-safety or logistics system.
- Use test accounts and sample data while demonstrating it.
- The API currently uses a simple user ID header for demo authentication. For production, replace this with signed sessions or JWT, add authorization protections, validation, HTTPS, rate limiting and deployment configuration.
- Do not commit passwords, virtual environments, database files, or `node_modules`.
