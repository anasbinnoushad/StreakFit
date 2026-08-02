# StreakFit

A mobile-responsive Django habit tracker that records daily fitness completions and automatically maintains consecutive streaks.

## Setup

1. Create a MySQL database named `streakfit`.
2. Set your connection values (PowerShell example):

   ```powershell
   $env:MYSQL_DATABASE = "streakfit"
   $env:MYSQL_USER = "root"
   $env:MYSQL_PASSWORD = "your-password"
   $env:MYSQL_HOST = "127.0.0.1"
   ```

3. Install packages and create the database tables:

   ```powershell
   python -m pip install -r requirements.txt
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

Sign into `/admin/`, create one or more `Habit` records for your user, then visit `/` to use the dashboard.
