from django.db import models

# Create your models here.

class Upload_dataset_model(models.Model):
    user_id = models.AutoField(primary_key = True)
    Dataset = models.FileField(null=True)
    File_size = models.CharField(max_length = 100) 
    Date_Time = models.DateTimeField(auto_now = True)
    
    class Meta:
        db_table = 'upload_dataset'

class RF(models.Model):
    RF_ID = models.AutoField(primary_key = True)
    Accuracy = models.FloatField(max_length = 100)
    Precession = models.FloatField(max_length = 100) 
    F1_Score = models.FloatField(max_length = 100)
    Recall = models.FloatField(max_length = 100)
    Name = models.TextField(max_length = 100)
    
    class Meta:
        db_table = 'RF_algo'

class RF2(models.Model):
    RF2_ID = models.AutoField(primary_key = True)
    Accuracy = models.FloatField(max_length = 100)
    Precession = models.FloatField(max_length = 100) 
    F1_Score = models.FloatField(max_length = 100)
    Recall = models.FloatField(max_length = 100)
    Name = models.TextField(max_length = 100)
    
    class Meta:
        db_table = 'RF2_algo'

class CNN(models.Model):
    CNN_ID= models.AutoField(primary_key = True)
    Accuracy = models.FloatField(max_length = 100)
    Validation_Accuracy = models.FloatField(max_length = 100) 
    Loss = models.FloatField(max_length = 100)
    Validation_Loss= models.FloatField(max_length = 100)
    Name = models.TextField(max_length = 100)
    
    class Meta:
        db_table = 'CNN_algo'

class YOLOv4(models.Model):
    YOLOv4_ID= models.AutoField(primary_key = True)
    Accuracy = models.FloatField(max_length = 100)
    Validation_Accuracy = models.FloatField(max_length = 100) 
    Loss = models.FloatField(max_length = 100)
    Validation_Loss= models.FloatField(max_length = 100)
    Name = models.TextField(max_length = 100)
    
    class Meta:
        db_table = 'YOLOv4_algo'




