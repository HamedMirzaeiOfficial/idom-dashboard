. venv/bin/activate

echo "virtualenv activated successfully"

export DEBUG=True
export DB_ENGINE=sqlite3
# Set STATIC_ROOT for production (Liara server)
export STATIC_ROOT=/usr/src/app/staticfiles

echo "Environment Variables Added"

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py makemigrations
python manage.py migrate
python manage.py runserver