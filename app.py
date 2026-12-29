"""Entrypoint retained for python app.py and Render's gunicorn app:app."""
from app_factory import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=False)
