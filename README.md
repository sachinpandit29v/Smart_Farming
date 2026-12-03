# Smart Agriculture Farming

A Django web application for crop recommendations, fertilizer recommendations,
leaf-disease prediction, and administration of users and uploaded datasets.

## Requirements

- Python 3.10
- MySQL
- The Python packages in `requirements.txt`

The application expects the crop and fertilizer training data in
`smart_farming_datasets/`. The leaf-disease page also expects
`Dataset/leaf_disease_cnn_model.h5`. The YOLOv4 weights file is not tracked
because it exceeds GitHub's 100 MB file limit.

## Local setup (Windows PowerShell)

1. Create and activate a virtual environment, then install dependencies:

   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

2. Create a local environment file and configure the database, secret key,
   email settings, and custom admin credentials:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` before starting the application. Create the MySQL database named
   in `DB_NAME` first. Use a unique `DJANGO_SECRET_KEY` and set credentials
   rather than committing them to source control.

3. Apply migrations and start Django:

   ```powershell
   python manage.py migrate
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/`.

Uploaded files, local databases, secrets, and the virtual environment are
excluded from Git. Configure `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY`, and
`DJANGO_ALLOWED_HOSTS` appropriately before any deployment; the development
secret-key fallback is not suitable for production.
