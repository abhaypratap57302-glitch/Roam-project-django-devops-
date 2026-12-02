FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install packages first so Docker can reuse this layer when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the project and collect static files into /app/staticfiles
COPY . .
RUN python manage.py collectstatic --noinput

# Run as a normal user, and keep the database in a folder that can be a volume
RUN useradd --create-home appuser \
    && mkdir /data \
    && chown appuser:appuser /data
USER appuser

ENV DJANGO_DB_PATH=/data/db.sqlite3
VOLUME /data
EXPOSE 8000

# Create/update the tables, add sample data once, then start gunicorn
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed && exec gunicorn --workers 2 --bind 0.0.0.0:8000 --access-logfile - wander.wsgi:application"]
