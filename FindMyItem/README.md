# FindMyItem

FindMyItem is a standalone Django lost-and-found board for a college campus. It has its own project settings, SQLite database, authentication/session cookies, templates, static assets, and local upload directory.

## Requirements

- Python 3.12 or newer
- pip

## Windows setup

Open PowerShell in this folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8005
```

Open [http://127.0.0.1:8005/](http://127.0.0.1:8005/). The first migration creates six fictional campus reports and a `findmyitem_demo` sample owner. That sample account has no usable password; register your own account to post, edit, resolve, or delete reports.

If PowerShell blocks environment activation, run commands using `.\.venv\Scripts\python.exe` instead.

## Features

- Register, log in, and log out with project-local Django authentication.
- Browse lost and found reports, search by item name or location, and view report details.
- Post lost/found reports with a date, description, campus location, and optional validated image (up to 5 MB).
- Edit, resolve, or delete only your own reports.
- Store uploaded images in this project's `media\report_photos` folder.

## Checks and tests

```powershell
python manage.py check
python manage.py test
```

The database is `db.sqlite3` in this folder. The sample reports use original locally stored illustrations in `media\report_photos\sample_reports`; uploaded files are also kept in `media\`. To start over, stop the server, remove `db.sqlite3`, and run migrations again.
