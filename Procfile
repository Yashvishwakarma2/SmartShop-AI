release: python manage.py migrate --noinput && python manage.py setup_roles
web: gunicorn smartshop_ai.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers ${WEB_CONCURRENCY:-2} --timeout 120
