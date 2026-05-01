# AgriAdvisory Documentation

## Bootstrap Sequence and Ops Documentation

### Requirements
- PostgreSQL 
- Redis
- Python 3.12+

### Running the Project Locally

1. **Environment Setup**
   Copy `.env.example` to `.env` if it exists, or create `.env` with required values:
   ```
   DB_ENGINE=django.db.backends.sqlite3
   # For production DB: django.db.backends.postgresql
   # DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
   REDIS_URL=redis://127.0.0.1:6379/0
   SECRET_KEY=dev-secret-key
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   AT_USERNAME=sandbox
   AT_API_KEY=your_at_key
   OPENWEATHER_API_KEY=your_owm_key
   GEMINI_API_KEY=your_gemini_key
   ```

2. **Database Migrations**
   ```bash
   python manage.py migrate
   ```

3. **Start Django Server**
   ```bash
   python manage.py runserver
   ```

4. **Start Celery Worker (In a separate terminal)**
   ```bash
   celery -A config worker --loglevel=info
   ```

5. **Start Celery Beat (In a separate terminal)**
   ```bash
   celery -A config beat --loglevel=info
   ```

6. **Static Files Collection (For Production)**
   ```bash
   python manage.py collectstatic --noinput
   ```

7. **Health Check Endpoint**
   An endpoint is available at `/health/` to periodically verify if the application, Database, and Redis are running normally.

### Deployment Operations
When scaling to production, do not run with `DEBUG=True`. Set `DEBUG=False` in your environment logic, which triggers fail-fast configuration policies for `SECRET_KEY`, APIs, and databases.
Ensure that Africa's Talking Webhooks are correctly registered in your provider dashboard.
