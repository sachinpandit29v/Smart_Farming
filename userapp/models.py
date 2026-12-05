from django.db import models


class UserDetails(models.Model):
    user_id = models.AutoField(primary_key=True)
    user_email = models.EmailField(max_length=50, unique=True, null=True, blank=True)
    user_username = models.CharField(max_length=50, null=True, blank=True)
    user_contact = models.CharField(max_length=15, null=True, blank=True)
    user_password = models.CharField(max_length=50, null=True, blank=True)  # Note: Never store plain passwords in real projects
    user_image = models.FileField(upload_to="images/", null=True, blank=True)
    user_status = models.CharField(max_length=20, null=True, blank=True, default="Accepted")

    # These two fields seem unused (you already have UserFeedbackModels)
    user_feedback = models.TextField(max_length=1000, null=True, blank=True)
    message = models.TextField(max_length=250, null=True, blank=True)

    class Meta:
        db_table = "user_details"   # Better name

    def __str__(self):
        return self.user_username or self.user_email or f"User {self.user_id}"


class UserFeedbackModels(models.Model):
    feed_id = models.AutoField(primary_key=True)
    star_feedback = models.TextField(max_length=900)
    star_rating = models.IntegerField()
    star_date = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    user_details = models.ForeignKey(UserDetails, on_delete=models.CASCADE, related_name="feedbacks")
    sentiment = models.CharField(max_length=20, null=True, blank=True)  # Fixed typo: sentment → sentiment

    class Meta:
        db_table = "user_feedback"

    def __str__(self):
        return f"Feedback by {self.user_details} - Rating: {self.star_rating}"


    class Dataset(models.Model):
        data_id = models.AutoField(primary_key=True)
        image = models.ImageField(upload_to="dataset_images/", null=True, blank=True)

        class Meta:
            db_table = "dataset"

        def __str__(self):
            return f"Dataset Image {self.data_id}"


class PredictionCount(models.Model):
    user = models.OneToOneField(UserDetails, on_delete=models.CASCADE, related_name="prediction_count")
    prediction_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        # Fixed: was self.user.username → now correctly uses user_username
        return f"{self.user.user_username} - Predictions: {self.prediction_count}"


class Predict_details(models.Model):
    predict_id = models.AutoField(primary_key=True)
    field_1 = models.CharField(max_length=60, null=True, blank=True)
    field_2 = models.CharField(max_length=60, null=True, blank=True)
    field_3 = models.CharField(max_length=60, null=True, blank=True)
    field_4 = models.CharField(max_length=60, null=True, blank=True)
    field_5 = models.CharField(max_length=60, null=True, blank=True)
    field_6 = models.CharField(max_length=60, null=True, blank=True)
    field_7 = models.CharField(max_length=60, null=True, blank=True)

    class Meta:
        db_table = "predict_detail"

    def __str__(self):
        return f"Prediction {self.predict_id}"