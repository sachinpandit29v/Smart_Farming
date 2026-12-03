# ============================================================
# Admin Views - Smart Agriculture Farming
# ============================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
import cv2
import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier

from userapp.models import UserDetails, UserFeedbackModels
from userapp.views import predict_leaf_disease
from adminapp.models import *


# ============================================================
# Dashboard & Basic Pages
# ============================================================

def admin_dashboard(request):
    all_users_count = UserDetails.objects.count()
    pending_users_count = UserDetails.objects.filter(user_status='pending').count()
    rejected_users_count = UserDetails.objects.filter(user_status='Rejected').count()
    accepted_users_count = UserDetails.objects.filter(user_status='Accepted').count()

    context = {
        'total_users': all_users_count,
        'pending_users': pending_users_count,
        'rejected_users': rejected_users_count,
        'accepted_users': accepted_users_count,
    }
    return render(request, 'admin/admin-dashboard.html', context)


def adminlogout(request):
    return redirect('admin_login')


# ============================================================
# User Management
# ============================================================

def pending_users(request):
    users = UserDetails.objects.filter(user_status="pending")
    return render(request, 'admin/admin-pendingusers.html', {"u": users})


def all_users(request):
    users = UserDetails.objects.all().order_by('-user_id')
    paginator = Paginator(users, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'admin/admin-allusers.html', {'all': page_obj})


def accept_user(request, id):
    user = get_object_or_404(UserDetails, user_id=id)
    user.user_status = "Accepted"
    user.save()
    messages.success(request, "User accepted successfully")
    return redirect("pending_users")


def reject_user(request, id):
    user = get_object_or_404(UserDetails, user_id=id)
    user.user_status = "Rejected"
    user.save()
    messages.warning(request, "User rejected")
    return redirect("pending_users")


def delete_user(request, id):
    user = get_object_or_404(UserDetails, user_id=id)
    user.delete()
    messages.info(request, "User deleted")
    return redirect("all_users")


# Backward-compatible names used by existing URL routes
delete_User = delete_user


def Admin_Accept_Button(request, x):
    return accept_user(request, x)


def Admin_Reject_Btn(request, x):
    return reject_user(request, x)


def Change_Status(request, id):
    """Toggle user status between Accepted and Rejected"""
    user = get_object_or_404(UserDetails, user_id=id)

    if user.user_status == "Accepted":
        user.user_status = "Rejected"          # Fixed: was == instead of =
    else:
        user.user_status = "Accepted"

    user.save()
    messages.success(request, "Status changed successfully")
    return redirect("all_users")


# ============================================================
# Dataset Management
# ============================================================

def upload_dataset(request):
    if request.method == 'POST' and 'data_file' in request.FILES:
        file = request.FILES['data_file']
        file_size = f"{round(file.size / 1024, 2)} kb"
        Upload_dataset_model.objects.create(File_size=file_size, Dataset=file)
        messages.success(request, 'Dataset uploaded successfully')
    return render(request, 'admin/admin-uploaddataset.html')


def viewdataset(request):
    dataset = Upload_dataset_model.objects.all().order_by('-id')
    paginator = Paginator(dataset, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'admin/admin-viewdataset.html', {
        'data': dataset,
        'user': page_obj
    })


def view_view(request):
    data = Upload_dataset_model.objects.last()
    if not data:
        messages.error(request, "No dataset uploaded yet.")
        return redirect('viewdataset')

    try:
        file_path = f'./media/{data.Dataset}'
        df = pd.read_csv(file_path)
        table = df.to_html(table_id='data_table', classes='table table-striped')
        return render(request, 'admin/admin-view-view.html', {'t': table})
    except Exception as e:
        messages.error(request, f"Error reading dataset: {e}")
        return redirect('viewdataset')


def delete_dataset(request, id):
    dataset = get_object_or_404(Upload_dataset_model, user_id=id)
    dataset.delete()
    messages.warning(request, 'Dataset deleted')
    return redirect('viewdataset')


def admin_dataset_btn(request):
    messages.success(request, 'Dataset Total: 6442 files uploaded successfully')
    return redirect('admin_uploaddataset')


# ============================================================
# Algorithm Pages (just render the template)
# ============================================================

def Randomalgo(request):
    return render(request, 'admin/randomforest.html')

# ============================================================
# Helper function to avoid code duplication
# ============================================================

def calculate_metrics(y_true, y_pred):
    """Calculate accuracy, precision, recall, f1"""
    accuracy = round(accuracy_score(y_true, y_pred) * 100, 2)
    precision = round(precision_score(y_true, y_pred, average='macro') * 100, 2)
    recall = round(recall_score(y_true, y_pred, average='macro') * 100, 2)
    f1 = round(f1_score(y_true, y_pred, average='macro') * 100, 2)
    return accuracy, precision, recall, f1


def prepare_crop_data():
    """Load and prepare Crop Recommendation dataset"""
    crop = pd.read_csv('smart_farming_datasets/Crop_recommendation.csv')
    label_encoder = LabelEncoder()
    crop['label'] = label_encoder.fit_transform(crop['label'])
    X = crop.drop('label', axis=1).values
    y = crop['label'].values
    return train_test_split(X, y, test_size=0.20, random_state=42)


def prepare_fertilizer_data():
    """Load and prepare Fertilizer dataset"""
    fertilizer = pd.read_csv('smart_farming_datasets/Fertilizer Prediction.csv')
    fertilizer.columns = fertilizer.columns.str.lower()
    fertilizer.rename({'humidity ': 'humidity'}, axis=1, inplace=True)
    fertilizer.drop_duplicates(inplace=True)

    soil_dict = {'Loamy': 1, 'Sandy': 2, 'Clayey': 3, 'Black': 4, 'Red': 5}
    crop_dict = {
        'Sugarcane': 1, 'Cotton': 2, 'Millets': 3, 'Paddy': 4, 'Pulses': 5,
        'Wheat': 6, 'Tobacco': 7, 'Barley': 8, 'Oil seeds': 9,
        'Ground Nuts': 10, 'Maize': 11
    }

    fertilizer['soil_num'] = fertilizer['soil type'].map(soil_dict)
    fertilizer['crop_num'] = fertilizer['crop type'].map(crop_dict)
    fertilizer = fertilizer.drop(['soil type', 'crop type'], axis=1)

    X = fertilizer.drop(['fertilizer name'], axis=1)
    y = fertilizer['fertilizer name']
    return train_test_split(X, y, test_size=0.2, random_state=42)


# ============================================================
# Random Forest Algorithm
# ============================================================

def Random_btn(request):
    try:
        X_train, X_test, y_train, y_test = prepare_crop_data()
        model = RandomForestClassifier(n_estimators=100, random_state=25)
        model.fit(X_train, y_train)
        test_pred = model.predict(X_test)

        accuracy, precision, recall, f1 = calculate_metrics(y_test, test_pred)

        RF.objects.create(
            Accuracy=accuracy, Precession=precision,
            F1_Score=f1, Recall=recall, Name="Random Forest Algorithm"
        )
        data = RF.objects.last()
        messages.success(request, 'Random Forest executed successfully')
        return render(request, 'admin/randomforest.html', {'i': data})
    except Exception as e:
        messages.error(request, f"Error: {e}")
        return render(request, 'admin/randomforest.html')


def Random_btn2(request):
    try:
        X_train, X_test, y_train, y_test = prepare_fertilizer_data()
        model = RandomForestClassifier(n_estimators=100, random_state=25)
        model.fit(X_train, y_train)
        test_pred = model.predict(X_test)

        accuracy, precision, recall, f1 = calculate_metrics(y_test, test_pred)

        RF2.objects.create(
            Accuracy=accuracy, Precession=precision,
            F1_Score=f1, Recall=recall, Name="Random Forest Algorithm"
        )
        data = RF2.objects.last()
        messages.success(request, 'Random Forest executed successfully')
        return render(request, 'admin/randomforest.html', {'j': data})
    except Exception as e:
        messages.error(request, f"Error: {e}")
        return render(request, 'admin/randomforest.html')


# ============================================================
# Graphs & Feedback
# ============================================================

def admin_graph(request):
    context = {
        'rf': RF.objects.last().Accuracy if RF.objects.exists() else 0,
        'rf2': RF2.objects.last().Accuracy if RF2.objects.exists() else 0,
    }

    if request.method == 'POST':
        image_file = request.FILES.get('disease_image')
        if image_file is None:
            messages.error(request, "Choose a leaf image to generate the disease detection graph.")
        else:
            image = cv2.imdecode(
                np.frombuffer(image_file.read(), dtype=np.uint8),
                cv2.IMREAD_COLOR,
            )
            try:
                context.update(predict_leaf_disease(image))
            except ValueError as error:
                messages.error(request, str(error))

    return render(request, 'admin/admin-graph.html', context)


def user_feedbacks(request):
    feed = UserFeedbackModels.objects.all().order_by('-star_Date')
    return render(request, 'admin/admin-feedbacks.html', {'back': feed})


def user_sentiment(request):
    feed = UserFeedbackModels.objects.all()
    return render(request, 'admin/admin-sentimentanalysis.html', {'back': feed})


def user_graph(request):
    # Note: still using old field name "sentment" — change to "sentiment" after you fix models
    context = {
        'vp': UserFeedbackModels.objects.filter(sentment='very positive').count(),
        'p': UserFeedbackModels.objects.filter(sentment='positive').count(),
        'n': UserFeedbackModels.objects.filter(sentment='negative').count(),
        'vn': UserFeedbackModels.objects.filter(sentment='very negative').count(),
        'ne': UserFeedbackModels.objects.filter(sentment='neutral').count(),
    }
    return render(request, 'admin/admin-feedback-graph.html', context)