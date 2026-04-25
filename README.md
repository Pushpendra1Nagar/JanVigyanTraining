# Jan Vigyan Digital Creator Training Platform

A full-featured Django web platform for tracking learners in the AIPSN Jan Vigyan Digital Creator program.

## Quick Start

```bash
# 1. Install dependencies
pip install django

# 2. Apply database migrations
python manage.py migrate

# 3. Run the development server
python manage.py runserver
```

Open http://127.0.0.1:8000 in your browser.

## Default Login Credentials

| Role | Username | Password | Access |
|------|----------|----------|--------|
| Admin/Coordinator | `admin` | `admin123` | Full admin dashboard |
| Sample Learner | `priya` | `jv123` | Learner portal |

## Features

### For Learners
- Personal dashboard with progress bar
- Module list with completion tracking
- Discussion forum per module
- Social media post tracker
- Assignment submission log

### For Admins (Coordinators)
- Overview stats: enrolled, active, completed, dropped, paid
- City-wise participation breakdown
- Module completion rates
- Full learner table with search
- Add new learners (auto-creates login)
- Manage course modules (add video, reading, resources)
- Content Showcase – best posts

## Project Structure

```
janvigyan/
├── manage.py
├── db.sqlite3          ← auto-created after migrate
├── janvigyan/
│   ├── settings.py
│   └── urls.py
└── tracker/
    ├── models.py       ← all data models
    ├── views.py        ← all view logic
    ├── urls.py
    ├── admin.py
    └── templates/tracker/
        ├── base.html
        ├── login.html
        ├── dashboard.html       ← learner home
        ├── module_detail.html
        ├── my_posts.html
        ├── admin_dashboard.html
        ├── learner_detail.html
        ├── add_learner.html
        ├── manage_modules.html
        └── showcase.html
```

## Adding Real Learners

Go to Admin Panel → Add Learner. Fill in their details — a Django login account is auto-created.
Their default password is whatever you enter (leave blank for `janvigyan123`).

## Deploying to Production

1. Set `DEBUG = False` in settings.py
2. Set a strong `SECRET_KEY`
3. Use PostgreSQL instead of SQLite
4. Run `python manage.py collectstatic`
5. Use gunicorn + nginx

---
Organised by All India Peoples Science Network (AIPSN)
