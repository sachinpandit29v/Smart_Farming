from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('adminapp', '0001_initial'),
    ]

    operations = [
        migrations.DeleteModel(name='DATASET'),
        migrations.DeleteModel(name='DT'),
        migrations.DeleteModel(name='DT2'),
        migrations.DeleteModel(name='SVM'),
        migrations.DeleteModel(name='SVM2'),
        migrations.DeleteModel(name='XGBoost'),
        migrations.DeleteModel(name='XGBoost2'),
    ]
