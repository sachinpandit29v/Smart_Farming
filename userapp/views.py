 
# -------------------- Standard Library --------------------
import os
import time

# -------------------- Third-party Libraries --------------------
import cv2
import numpy as np
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.models import load_model

# -------------------- Django Imports --------------------
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import default_storage

# -------------------- Your Project Models --------------------
from userapp.models import UserDetails, UserFeedbackModels


# ============================================================
# Global Settings / Model Loading
# ============================================================

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(PROJECT_ROOT, 'Dataset', 'leaf_disease_cnn_model.h5')

try:
    disease_model = load_model(MODEL_PATH)
except Exception as e:
    print(f"Error loading disease model: {e}")
    disease_model = None

# Class names for leaf disease prediction
CLASS_NAMES = [
    'Apple:-Alternaria_Leaf_Spot', 'Apple-Brown_Spot', 'Apple-Gray_Spot', 'Apple-Rust',
    'Banana-Black_Sigatoka_Disease', 'Banana-Bract_Mosaic_Virus_Disease', 'Banana-Insect_Pest_Disease',
    'Banana-Moko_Disease', 'Banana-Panama_Disease', 'Banana-Yellow_Sigatoka_Disease',
    'Citrus-Black Spot', 'Citrus-Canker', 'Citrus-Greening', 'Citrus:-Melanose',
    'Coconut-CCI_Caterpillars', 'Coconut-CCI_Leaflets', 'Coconut-WCLWD_Drying_of_Leaflets',
    'Coconut-WCLWD_Flaccidity', 'Coconut-WCLWD_Yellowing', 'Cotton-American_Bollworm',
    'Cotton-Anthracnose', 'Cotton-Aphids', 'Cotton-Army_Worm', 'Cotton-Bacterial_Blight',
    'Cotton:-Bacterial_Blight-in_Cotton', 'Cotton-Boll_Rot', 'Cotton-Bollworm', 'Cotton-Cotton_Aphid',
    'Cotton-Cotton_Mealy_Bug', 'Cotton-Cotton_Whitefly', 'Cotton-Pink_Bollworm', 'Cotton-Powdery_Mildew',
    'Cotton-Red_Cotton_Bug', 'Cotton-Target_Spot', 'Cotton-Thrips_on_Cotton', 'Maize-Ear_Rot',
    'Maize-Fall_Armyworm', 'Maize-Stem_Borer', 'Papaya-Ring_Spot', 'Rice-Last', 'Sugarcane-Mesiac_Sugarcane',
    'Sugarcane-Red_Rot', 'Sugarcane-Red_Rust', 'Wheat-Wheat_Aphid', 'Wheat-Wheat_Black_Rust',
    'Wheat-Wheat_Brown_Leaf_Rust', 'Wheat-Wheat_Leaf_Blight', 'Wheat-Wheat_Mite', 'Wheat-Wheat_Powdery_Mildew',
    'Wheat-Wheat_Sab', 'Wheat-Wheat_Slim_Py', 'Wheat-Weut_Esowan'
]


# ============================================================
# Simple Page Views
# ============================================================

def user_index(request):
    return render(request, 'user/user-index.html')


def user_about(request):
    return render(request, 'user/about.html')


def user_contact(request):
    return render(request, 'user/contact.html')


def user_forgotpassword(request):
    return render(request, 'user/user-forgotpwd.html')


# ============================================================
# Authentication Views
# ============================================================

def user_register(request):
    if request.method == "POST":
        username = request.POST.get("register_username")
        email = request.POST.get("register_email")
        password = request.POST.get("register_password")
        contact = request.POST.get("register_contact")
        profile = request.FILES.get("register_choosefile")

        # Check if email already exists
        if UserDetails.objects.filter(user_email=email).exists():
            messages.warning(request, "Email already registered. Please login.")
            return redirect("user_login")

        # Create new user
        UserDetails.objects.create(
            user_username=username,
            user_email=email,
            user_password=password,   # Note: In real projects, hash the password!
            user_contact=contact,
            user_image=profile,
            user_status="Accepted",
        )
        messages.success(request, "Registration successful! Please login.")
        return redirect("user_login")

    return render(request, 'user/register.html')


def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('user_email')
        password = request.POST.get('user_password')

        try:
            user = UserDetails.objects.get(user_email=email)

            if user.user_password == password:
                if (user.user_status or "").casefold() == "rejected":
                    messages.warning(request, 'Your account has been rejected.')
                else:
                    request.session['user_id'] = user.user_id
                    messages.success(request, 'Login successful')
                    return redirect('user_dashboard')
            else:
                messages.error(request, 'Incorrect password.')

        except UserDetails.DoesNotExist:
            messages.error(request, 'Login credentials are incorrect.')

    return render(request, 'user/user-login.html')


def userlogout(request):
    try:
        user_id = request.session.get("user_id")
        if user_id:
            user = UserDetails.objects.get(user_id=user_id)

            # Save last login time and date
            current_time = time.strftime('%H:%M:%S')
            current_date = time.strftime('%Y-%m-%d')
            user.last_login_time = current_time
            user.last_login_date = current_date
            user.save()

            # Clear session
            del request.session['user_id']
    except Exception:
        pass

    messages.info(request, 'You are logged out.')
    return redirect('user_login')


def user_admin(request):
    if request.session.get("admin_authenticated"):
        return redirect("admin_dashboard")

    if request.method == "POST":
        admin_email = (request.POST.get("admin_email") or "").strip()
        admin_password = request.POST.get("admin_password")
        configured_email = os.getenv("ADMIN_LOGIN_EMAIL", "").strip()
        configured_password = os.getenv("ADMIN_LOGIN_PASSWORD", "")

        if not configured_email or not configured_password:
            messages.error(
                request,
                "Admin login is not configured. Set ADMIN_LOGIN_EMAIL and "
                "ADMIN_LOGIN_PASSWORD in your .env file, then restart the server.",
            )
            return redirect("user_admin")

        if (
            admin_email.casefold() == configured_email.casefold()
            and admin_password == configured_password
        ):
            request.session.flush()
            request.session["admin_authenticated"] = True
            messages.success(request, 'Login successful')
            return redirect("admin_dashboard")

        messages.error(request, "Login credentials were incorrect.")
        return redirect("user_admin")

    return render(request, 'user/admin.html')


# ============================================================
# User Profile & Dashboard
# ============================================================

def user_dashboard(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect('user_login')

    user = UserDetails.objects.get(user_id=user_id)

    return render(request, 'user/user-dashboard.html', {
        'la': user,
    })


def user_profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('user_login')

    user = UserDetails.objects.get(user_id=user_id)

    if request.method == 'POST':
        user.user_username = request.POST.get('full_name', user.user_username)
        user.user_email = request.POST.get('email_address', user.user_email)
        user.user_contact = request.POST.get('contact_number', user.user_contact)
        new_password = request.POST.get('password')
        if new_password:
            user.user_password = new_password

        # Update image only if a new one is uploaded
        if 'image' in request.FILES:
            user.user_image = request.FILES['image']

        user.save()
        messages.success(request, 'Profile updated successfully!')

    return render(request, 'user/profile.html', {'i': user})


# ============================================================
# Feedback View (with Sentiment Analysis)
# ============================================================

def user_feedback(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('user_login')

    user = UserDetails.objects.get(user_id=user_id)

    if request.method == 'POST':
        u_feedback = request.POST.get('feedback')
        u_rating = request.POST.get('rating')

        if not u_feedback:
            messages.error(request, "Feedback cannot be empty.")
            return redirect('user_feedback')   # Make sure this URL name exists

        # Sentiment analysis using VADER
        analyzer = SentimentIntensityAnalyzer()
        score = analyzer.polarity_scores(u_feedback)
        compound = score['compound']

        if compound >= 0.5:
            sentiment = 'very positive'
        elif compound > 0:
            sentiment = 'positive'
        elif compound <= -0.5:
            sentiment = 'very negative'
        elif compound < 0:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        # Save feedback
        user.star_feedback = u_feedback
        user.star_rating = u_rating
        user.save()

        UserFeedbackModels.objects.create(
            user_details=user,
            star_feedback=u_feedback,
            star_rating=u_rating,
            sentiment=sentiment
        )

        messages.success(request, 'Feedback sent successfully!')

    return render(request, 'user/user-feedback.html')


# ============================================================
# Crop Prediction View
# ============================================================

def user_crop_prediction(request):
    if request.method == 'POST':
        crop_csv_path = os.path.join(
            PROJECT_ROOT, 'smart_farming_datasets', 'Crop_recommendation.csv'
        )

        try:
            crop = pd.read_csv(crop_csv_path)
        except Exception as e:
            messages.error(request, f"Could not load dataset: {e}")
            return render(request, 'user/crop-prediction.html')

        # Features and target
        X = crop.drop('label', axis=1)
        y = crop['label']

        # Get form values
        try:
            N = int(request.POST.get('N'))
            P = int(request.POST.get('P'))
            K = int(request.POST.get('K'))
            temperature = float(request.POST.get('temperature'))
            humidity = float(request.POST.get('humidity'))
            ph = float(request.POST.get('ph'))
            rainfall = float(request.POST.get('rainfall'))
        except (TypeError, ValueError):
            messages.error(request, "Please enter valid numbers.")
            return render(request, 'user/crop-prediction.html')

        # Create input dataframe
        input_data = pd.DataFrame({
            'N': [N],
            'P': [P],
            'K': [K],
            'temperature': [temperature],
            'humidity': [humidity],
            'ph': [ph],
            'rainfall': [rainfall],
        })

        # Make sure columns are in the same order as training data
        input_data = input_data[X.columns]

        # Train-test split and train model (Note: training every time is slow)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.20, random_state=42
        )

        rf_classifier = RandomForestClassifier(n_estimators=100, random_state=25)
        rf_classifier.fit(X_train, y_train)

        # Evaluation metrics
        test_prediction = rf_classifier.predict(X_test)
        accuracy = round(accuracy_score(y_test, test_prediction) * 100, 2)
        precision = round(precision_score(y_test, test_prediction, average='macro', zero_division=0) * 100, 2)
        recall = round(recall_score(y_test, test_prediction, average='macro', zero_division=0) * 100, 2)
        f1 = round(f1_score(y_test, test_prediction, average='macro', zero_division=0) * 100, 2)

        # Make prediction
        crop_prediction = rf_classifier.predict(input_data)[0]

        context = {
            "accuracy": accuracy,
            "precision": precision,
            "f1": f1,
            "recall": recall,
            "crop_prediction": crop_prediction
        }
        return render(request, 'user/crop-prediction.html', context)

    return render(request, 'user/crop-prediction.html')


# ============================================================
# Fertilizer Recommendation View
# ============================================================

def user_fertilizer_recommendation(request):
    if request.method == 'POST':
        fertilizer_csv_path = os.path.join(
            PROJECT_ROOT,
            'smart_farming_datasets',
            'fertilizer_cleaned.csv'
        )

        try:
            fertilizer = pd.read_csv(fertilizer_csv_path)
            fertilizer.columns = fertilizer.columns.str.lower()
        except Exception as e:
            messages.error(request, f"Could not load dataset: {e}")
            return render(request, 'user/fertilizer-recommendation.html')

        # Encode categorical columns
        soil_encoder = LabelEncoder()
        crop_encoder = LabelEncoder()

        fertilizer['soil_num'] = soil_encoder.fit_transform(fertilizer['soil type'])
        fertilizer['crop_num'] = crop_encoder.fit_transform(fertilizer['crop type'])

        X = fertilizer.drop(['fertilizer name', 'soil type', 'crop type'], axis=1)
        y = fertilizer['fertilizer name']

        # Get form values
        try:
            temperature = int(request.POST.get('Temperature'))
            humidity = int(request.POST.get('Humidity'))
            moisture = int(request.POST.get('Moisture'))
            soil = request.POST.get('soil_type')
            crop = request.POST.get('Crop_type')
            nitrogen = int(request.POST.get('Nitrogen'))
            potassium = int(request.POST.get('Potassium'))
            phosphorous = int(request.POST.get('Phosphorous'))
        except (TypeError, ValueError):
            messages.error(request, "Please enter valid numbers.")
            return render(request, 'user/fertilizer-recommendation.html')

        # Encode soil and crop
        try:
            soil_num = soil_encoder.transform([soil])[0]
            crop_num = crop_encoder.transform([crop])[0]
        except ValueError:
            messages.error(request, "Invalid Soil Type or Crop Type selected.")
            return render(request, 'user/fertilizer-recommendation.html')

        # Create input dataframe (note the spelling "temparature" matches your dataset)
        input_data = pd.DataFrame({
            'temparature': [temperature],
            'humidity': [humidity],
            'moisture': [moisture],
            'soil_num': [soil_num],
            'crop_num': [crop_num],
            'nitrogen': [nitrogen],
            'potassium': [potassium],
            'phosphorous': [phosphorous]
        })

        # Match column order
        input_data = input_data[X.columns]

        # Train model
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        rf_classifier = RandomForestClassifier(n_estimators=100, random_state=25)
        rf_classifier.fit(X_train, y_train)

        # Metrics
        test_prediction = rf_classifier.predict(X_test)
        accuracy = round(accuracy_score(y_test, test_prediction) * 100, 2)
        precision = round(precision_score(y_test, test_prediction, average='macro', zero_division=0) * 100, 2)
        recall = round(recall_score(y_test, test_prediction, average='macro', zero_division=0) * 100, 2)
        f1 = round(f1_score(y_test, test_prediction, average='macro', zero_division=0) * 100, 2)

        # Prediction
        recommended_fertilizer = rf_classifier.predict(input_data)[0]

        context = {
            "accuracy": accuracy,
            "precision": precision,
            "f1": f1,
            "recall": recall,
            "recommended_fertilizer": recommended_fertilizer
        }
        return render(request, 'user/fertilizer-recommendation.html', context)

    return render(request, 'user/fertilizer-recommendation.html')


# ============================================================
# Leaf Disease Detection View
# ============================================================

def predict_leaf_disease(opencv_image):
    if disease_model is None:
        raise ValueError("Disease detection model is not loaded.")
    if opencv_image is None:
        raise ValueError("Failed to load the image.")

    opencv_image = cv2.resize(opencv_image, (128, 128))
    opencv_image = opencv_image.astype('float32') / 255.0
    opencv_image = np.expand_dims(opencv_image, axis=0)

    scores = np.asarray(disease_model.predict(opencv_image))[0]
    predicted_class_index = int(np.argmax(scores))
    result = CLASS_NAMES[predicted_class_index]
    if '-' in result:
        plant, disease = result.split('-', 1)
    else:
        plant, disease = result, "Unknown"

    top_indices = np.argsort(scores)[-5:][::-1]
    chart_data = [
        {
            'label': CLASS_NAMES[int(index)],
            'score': round(float(scores[index]) * 100, 2),
        }
        for index in top_indices
    ]

    return {
        'prediction': f"This is a {plant} leaf with {disease}.",
        'disease_chart_data': chart_data,
    }


def user_disease_detection(request):
    if request.method == 'POST' and 'data_file' in request.FILES:
        if disease_model is None:
            messages.error(request, "Disease detection model is not loaded.")
            return render(request, 'user/disease-detection.html')

        plant_image = request.FILES['data_file']

        # Save temporarily
        image_path = default_storage.save(f'temp_images/{plant_image.name}', plant_image)
        full_image_path = default_storage.path(image_path)

        # Read image
        opencv_image = cv2.imread(full_image_path)

        try:
            context = predict_leaf_disease(opencv_image)
        except ValueError as error:
            messages.error(request, str(error))
            return render(request, 'user/disease-detection.html')

        return render(request, 'user/disease-detection.html', context)

    return render(request, 'user/disease-detection.html')