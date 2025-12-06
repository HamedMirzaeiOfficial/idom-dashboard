. venv/bin/activate

echo "virtualenv activated successfully"

export DEBUG=True
export DB_ENGINE=sqlite3
# STATIC_ROOT will use BASE_DIR/static by default (user has write access)
# For Liara/Docker, set STATIC_ROOT environment variable in server settings

echo "Environment Variables Added"

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py makemigrations
python manage.py migrate
python manage.py runserver