# 🎓 Application Tracker

A desktop application to track **Master's degree applications** (Tunisia) and **job applications** in one place: store credentials and documents securely, search and filter, view dashboards, and never miss a deadline.

Built with **Python + PyQt6 + SQLite** using a clean, layered (MVVM + Repository + Service) architecture.

## ✨ Features

- 🔐 **Authentication** — register/login with bcrypt-hashed passwords
- 🎓 **Master's tracking** — academic info, portal credentials (encrypted), status workflow
- 💼 **Job tracking** — companies, titles, statuses, follow-up dates
- 📊 **Dashboard** — statistics cards and pie/bar charts
- 🔎 **Search & filter** — by university, faculty, status, company, and more
- 📎 **Document manager** — attach, open, and store PDFs/CVs safely
- ⏰ **Reminders** — upcoming deadlines and follow-ups on login
- 📤 **Export** — CSV, Excel, and PDF reports
- 💾 **Backup & restore** — one-click database safety

## 🖥️ Screenshots

> Add screenshots in `docs/` and link them here.

| Login | Dashboard | Master's |
|-------|-----------|----------|
| ![login](docs/login.png) | ![dashboard](docs/dashboard.png) | ![masters](docs/masters.png) |

## 🚀 Installation (from source)

**Requirements:** Python 3.10+

```bash
# 1. Clone
git clone https://github.com/<your-username>/application-tracker.git
cd application-tracker

# 2. Create & activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 3. Install
pip install -e .

# 4. Run
python -m app_tracker.main
```

## 🧪 Running tests

```bash
pytest -v
```

## 📦 Building a standalone .exe (Windows)

```bash
pip install pyinstaller
pyinstaller --noconfirm --windowed --name ApplicationTracker src/app_tracker/main.py
```

The executable appears in `dist/ApplicationTracker/`.

## 🏗️ Architecture

```
Presentation (PyQt6 Views + ViewModels)
        ↓
Services (business logic, validation, security)
        ↓
Repositories (SQL data access)
        ↓
SQLite database
```

- **Domain**: plain dataclasses (`User`, `MasterApplication`, …)
- **Repositories**: the only layer that touches SQL
- **Services**: validation, hashing/encryption, business rules
- **Presentation**: PyQt6 UI, kept logic-free via MVVM

## 🔒 Security

- Account passwords are **hashed** with bcrypt (one-way, salted).
- Portal passwords are **encrypted** with Fernet (recoverable).
- All queries are parameterized (SQL-injection safe).
- The database and encryption key live in the OS user-data folder and are never committed.

## 📄 License

MIT — see [LICENSE](LICENSE).
