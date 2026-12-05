# Smart Agriculture Farming

A Django web application that provides crop and fertilizer recommendations, leaf-disease classification, farmer account pages, and administration tools for user and feedback data.

## Project Overview

The project combines form-based farm data entry with machine-learning predictions. On recommendation requests, the application loads a local CSV dataset, trains a scikit-learn Random Forest classifier, calculates evaluation metrics, and returns a prediction. Leaf-disease requests are evaluated by a pre-trained Keras model stored in the repository. User feedback is stored with a sentiment label calculated using VADER.

The application has separate public/farmer and custom administrator interfaces. Django's default database configuration is MySQL; it is configured through environment variables loaded from `.env`.

## Objectives

- Provide crop recommendations from soil and weather measurements.
- Recommend fertilizer from crop, soil, and nutrient inputs.
- Classify uploaded leaf images using the included trained model.
- Let farmers manage their profile and submit rated feedback.
- Give administrators tools to manage registered users and review feedback and model evaluation results.

## Key Features

### Farmer-facing pages

- Public home, About, Contact, login, and registration pages.
- User registration and session-based login/logout.
- Registration currently creates accounts with an `Accepted` status.
- Dashboard and profile editing for logged-in users.
- Crop recommendation from nitrogen, phosphorus, potassium, temperature, humidity, pH, and rainfall.
- Fertilizer recommendation from temperature, humidity, moisture, soil type, crop type, and nutrient values.
- Leaf-disease classification from an uploaded image. The image is resized to 128 × 128 and normalized before prediction.
- Feedback submission with a star rating and VADER sentiment classification.

### Administrator pages

- A custom administrator login configured with environment variables.
- Dashboard counts for total, accepted, and rejected users.
- Paginated user list, user deletion, and accepted/rejected status toggling.
- Random Forest evaluation pages for crop and fertilizer datasets; accuracy, precision, recall, and F1 score are stored in the database.
- Feedback list, sentiment view, sentiment chart, and a disease-image evaluation page.

## Technologies Used

| Technology | Version/configuration | Use |
|---|---|---|
| Python | 3.10 (the checked project environment uses 3.10.11) | Application runtime |
| Django | 4.2 | Web framework, templates, sessions, messages, ORM, and migrations |
| MySQL | Configured as the default database backend | Application database |
| mysqlclient | 2.3.2 | Django MySQL database driver |
| NumPy | 2.2.6 | Numerical and image-array operations |
| pandas | 2.3.3 | CSV loading and tabular data preparation |
| scikit-learn | 1.7.2 | Random Forest, label encoding, train/test splitting, and evaluation metrics |
| TensorFlow | 2.21.0 | Loading and running the trained Keras leaf-disease model |
| OpenCV | 5.1.0.95 | Reading, resizing, and preparing uploaded leaf images |
| VADER Sentiment | 3.3.2 | Feedback sentiment scoring |
| python-dotenv | 1.1.1 | Loading local `.env` configuration |
| HTML, CSS, JavaScript | — | Page templates and browser behavior |
| Bootstrap, Bootstrap Icons, Chart.js | Loaded by templates from CDNs | Layout, icons, and charts |

The exact Python package pins are in [`requirements.txt`](requirements.txt). Front-end libraries are loaded from external CDNs, so pages using those assets require network access in the browser.

## Machine Learning Algorithms

| Functionality | Implementation |
|---|---|
| Crop recommendation | `sklearn.ensemble.RandomForestClassifier`, trained from `Crop_recommendation.csv` when a prediction is submitted |
| Fertilizer recommendation | `RandomForestClassifier`, trained from `fertilizer_cleaned.csv` when a recommendation is submitted; soil and crop categories are label-encoded |
| Crop/fertilizer evaluation in the admin tools | Random Forest classifiers evaluated with a train/test split; accuracy, macro precision, macro recall, and macro F1 are calculated |
| Leaf-disease detection | A pre-trained Keras model loaded from `Dataset/leaf_disease_cnn_model.h5`; class labels are defined in `userapp/views.py` |
| Feedback sentiment | VADER sentiment analyzer; results are stored as sentiment categories with the feedback |

The Random Forest models are fitted during each relevant request; the application does not load a serialized Random Forest model. The checked-in YOLOv4-named model-metrics schema/template assets do not correspond to a YOLO inference path in the current Python views.

## Project Structure

```text
Smart_Agriculture_Farming/
├── manage.py
├── requirements.txt
├── .env.example
├── crop_cleaned.csv
├── Dataset/
│   └── leaf_disease_cnn_model.h5
├── smart_farming_datasets/
│   ├── Crop_recommendation.csv
│   ├── Fertilizer Prediction.csv
│   ├── Fertilizer recommendation.csv
│   └── fertilizer_cleaned.csv
├── Smart_Agriculture_Farming/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── userapp/
│   ├── models.py
│   ├── views.py
│   ├── admin.py
│   ├── tests.py
│   └── migrations/
├── adminapp/
│   ├── models.py
│   ├── views.py
│   ├── admin.py
│   ├── tests.py
│   └── migrations/
├── assets/
│   ├── templates/
│   │   ├── user/
│   │   └── admin/
│   └── static/
│       ├── user/
│       └── admin/
└── media/                 # Runtime uploads; excluded from Git
```

`settings.py` points Django templates and static files at `assets/templates` and `assets/static`. User-uploaded files use the `media/` directory.

### Main data models

- `UserDetails`: custom farmer account, profile, status, and uploaded image data.
- `UserFeedbackModels`: feedback text, rating, submission date, and sentiment.
- `PredictionCount` and `Predict_details`: additional model definitions; current views do not use them for dashboard prediction counts or prediction history.
- `RF` and `RF2`: persisted Random Forest evaluation metrics for crop and fertilizer datasets.
- `CNN` and `YOLOv4`: metric model definitions exist, but current views do not populate them.

## System Requirements

- Windows with PowerShell.
- Python 3.10 and `pip`.
- A running MySQL server and a MySQL account with permission to create/use the application database.
- Sufficient disk space for the Python dependencies and the included disease model.
- Browser network access for front-end libraries loaded from CDNs.

The repository does not pin a MySQL server version.

## Installation and Setup

Run the following commands from the repository root in Windows PowerShell.

### 1. Create a virtual environment and install dependencies

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell prevents environment activation, leave it inactive and use `.\.venv\Scripts\python.exe` instead of `python` in the remaining commands.

### 2. Create and configure `.env`

```powershell
Copy-Item .env.example .env
notepad .env
```

Set a unique `DJANGO_SECRET_KEY`, then configure database and administrator values. For example, replace the placeholders below with values for your own machine:

```dotenv
DJANGO_SECRET_KEY=<your-generated-secret-key>
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_ENGINE=django.db.backends.mysql
DB_NAME=Smart_Agriculture_Farming
DB_USER=<your-mysql-username>
DB_PASSWORD=<your-mysql-password>
DB_HOST=localhost
DB_PORT=3306

ADMIN_LOGIN_EMAIL=<your-admin-email>
ADMIN_LOGIN_PASSWORD=<your-unique-admin-password>
```

Generate a secret key from the activated environment with:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the output into `.env`; do not commit `.env`. Both custom administrator values must be set for administrator login to succeed. Restart the server after changing environment values.

SMTP settings are present in `.env.example` and `settings.py`, but the current views do not send email.

## Database Configuration

The default database engine in `settings.py` is MySQL (`django.db.backends.mysql`), with the default database name `Smart_Agriculture_Farming`. Create that database before running migrations. For a local MySQL installation with the `mysql` command available on `PATH`:

```powershell
mysql -u root -p -e "CREATE DATABASE Smart_Agriculture_Farming CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

Enter the MySQL account password when prompted, then set matching `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` values in `.env`. If you use another database name, create it and use the same name in `DB_NAME`.

Apply the project and Django migrations:

```powershell
python manage.py migrate
```

A local `db.sqlite3` file may exist in a development checkout, but the configured default backend is MySQL; Django will not use that SQLite file with the default settings.

## Dataset Information

| File | Size/data | Used by current code |
|---|---|---|
| `smart_farming_datasets/Crop_recommendation.csv` | 2,200 rows; N, P, K, temperature, humidity, pH, rainfall, and crop label | User crop recommendation and admin crop evaluation |
| `smart_farming_datasets/fertilizer_cleaned.csv` | 99 rows; temperature, humidity, moisture, soil type, crop type, nutrients, and fertilizer name | User fertilizer recommendation |
| `smart_farming_datasets/Fertilizer Prediction.csv` | 99 rows; fertilizer prediction fields | Admin fertilizer evaluation |
| `smart_farming_datasets/Fertilizer recommendation.csv` | 99 rows; includes additional derived/categorical columns | Present in the repository; no current Python view references it |
| `crop_cleaned.csv` | 2,200 rows with the crop recommendation schema | Present at the repository root; no current Python view references it |

The disease-classification weights are stored at `Dataset/leaf_disease_cnn_model.h5` and are loaded by `userapp/views.py`. Disease detection cannot run if that file is missing or fails to load.

A `Dataset/yolov4_model.h5` file may be present in a local working copy, but it is excluded by `.gitignore` and is not loaded by the current application code. It is not required to run the implemented disease-detection flow.

Dataset source attribution and redistribution licenses are not documented in the checked-in project files; verify them before redistributing the data.

## How to Run the Project

After configuring MySQL and applying migrations:

```powershell
python manage.py check
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in a browser. Stop the development server with `Ctrl+C`.

### Application URLs

| URL | Page/function |
|---|---|
| `/` | Public home page |
| `/user-about` | About page |
| `/user-contact` | Contact page |
| `/user-register` | Farmer registration |
| `/user_login` | Farmer login |
| `/user-dashboard` | Farmer dashboard; requires a logged-in user session |
| `/user-profile` | Farmer profile |
| `/user_crop_prediction` | Crop recommendation |
| `/user_fertilizer_recommendation` | Fertilizer recommendation |
| `/user_disease_detection` | Leaf-disease detection |
| `/user-feedback` | Feedback submission |
| `/userlogout/` | Farmer logout |
| `/user-forgotpassword` | Forgot-password page; currently a static form without a reset handler |
| `/user-admin` | Custom administrator login |
| `/admin-dashboard` | Administrator dashboard |
| `/all-users` | User-management list |
| `/admin-change-status/<id>` | Toggle a user's accepted/rejected status |
| `/Random_btn` | Run crop-data Random Forest evaluation |
| `/Random_btn2` | Run fertilizer-data Random Forest evaluation |
| `/Randomalgo` | Random Forest evaluation page |
| `/admin-graph` | Disease-image and evaluation graph page |
| `/user-feedbacks` | Administrator feedback list |
| `/user-sentiment` | Administrator sentiment view |
| `/user-graph` | Feedback sentiment graph |
| `/admin/` | Django's built-in admin site; separate from the custom administrator portal |

For the custom administrator portal, open `/user-admin` and use the values configured as `ADMIN_LOGIN_EMAIL` and `ADMIN_LOGIN_PASSWORD` in `.env`. For a farmer account, register at `/user-register` and then sign in at `/user_login`.

## Application Modules

### `userapp`

Contains farmer account and feedback models, public and authenticated page views, crop/fertilizer recommendations, leaf-disease inference, and sentiment analysis. Its schema changes are in `userapp/migrations/`.

### `adminapp`

Contains administrator dashboard, user-management, evaluation, and feedback-analysis views, along with metric models. Its schema changes are in `adminapp/migrations/`.

### `Smart_Agriculture_Farming`

Contains Django settings, root URL routing, and ASGI/WSGI entry points.

### `assets`

Contains the user and administrator Django templates plus static CSS, JavaScript, and image assets.

## Screenshots

No screenshots are tracked in the repository. The `media/` directory is ignored because it is used for local uploads and runtime files.

## Future Enhancements

These are suggestions, not currently implemented features:

- Hash farmer passwords and use Django's authentication/password-validation facilities.
- Cache or persist trained recommendation models rather than fitting them on every request.
- Implement and test a complete password-reset/email-verification flow.
- Add upload validation, storage cleanup, and broader authorization checks for administrative endpoints.
- Add tracked screenshots and document the source/license of each dataset.

## Security and Deployment Notes

- `UserDetails.user_password` is currently stored directly rather than hashed. Do not use real or sensitive passwords with this application as-is.
- The custom administrator credentials are read from `.env`; keep this file private.
- `DJANGO_DEBUG` defaults to `True` for local development. Set `DJANGO_DEBUG=False`, a secure `DJANGO_SECRET_KEY`, and production `DJANGO_ALLOWED_HOSTS` before deployment.
- Review authorization on all administrative and prediction endpoints, file-upload handling, and database credentials before exposing the application publicly.
- The forgot-password page currently renders a form only; no password-reset handler or email workflow is implemented. An OTP template exists, but it is not connected to a URL in the current route configuration.

## Author Information

**Author:** Sachin Pandit (name recorded in repository commit history)
**Repository:** [sachinpandit29v/Smart_Farming](https://github.com/sachinpandit29v/Smart_Farming)
