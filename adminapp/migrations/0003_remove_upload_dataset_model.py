from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('adminapp', '0002_remove_obsolete_algorithm_models'),
    ]

    operations = [
        migrations.DeleteModel(name='Upload_dataset_model'),
    ]
