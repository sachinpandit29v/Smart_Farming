from django.db import migrations, models


def enable_existing_user_accounts(apps, schema_editor):
    user_details = apps.get_model('userapp', 'UserDetails')
    users = user_details.objects.using(schema_editor.connection.alias)
    users.filter(user_status__iexact='Rejected').update(user_status='Rejected')
    users.exclude(user_status__iexact='Rejected').update(user_status='Accepted')


class Migration(migrations.Migration):

    dependencies = [
        ('userapp', '0002_rename_data_id_dataset_data_id_and_more'),
    ]

    operations = [
        migrations.RunPython(
            enable_existing_user_accounts,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name='userdetails',
            name='user_status',
            field=models.CharField(
                blank=True,
                default='Accepted',
                max_length=20,
                null=True,
            ),
        ),
    ]
