# AgriAdvisory Operational Runbook

## Database Backup and Restore

### Backup
```bash
pg_dump -U agriadvisory_user -F c -b -v -f /backups/agriadvisory_$(date +%Y%m%d).dump agriadvisory_db
```

### Restore
```bash
pg_restore -U agriadvisory_user -d agriadvisory_db -1 /backups/agriadvisory_YYYYMMDD.dump
```

## Health Checks

A basic health check endpoint is available (or should be exposed) to verify DB and Redis connectivity.
To manually verify:
```bash
# Check Gunicorn service
systemctl status gunicorn

# Check Celery workers
systemctl status celery
systemctl status celerybeat

# Check Redis
redis-cli ping
```

## Monitoring
Logs are structured and available in `/var/www/agriadvisory/django_error.log`. 
For Datadog/ELK, configure the agent to tail this file and parse the JSON formatter configured in `settings.LOGGING`.

## Common Issues

### Stuck Celery Tasks
If SMS or Weather tasks stop processing:
1. Check RabbitMQ / Redis queue length: `redis-cli llen celery`
2. Restart worker: `sudo systemctl restart celery`

### Missing Weather Data
If OpenWeather API fails:
1. Verify `OPENWEATHER_API_KEY` in `.env`.
2. Check `django_error.log` for rate-limit HTTP 429 errors.
