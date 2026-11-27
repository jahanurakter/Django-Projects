from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        ('purchases', '0002_purchasemodel_user_supplier'),
    ]

    operations = [
        migrations.RenameField(
            model_name='purchasemodel',
            old_name='user',
            new_name='purchased_by',
        ),
        migrations.RenameField(
            model_name='purchasemodel',
            old_name='unitprice',
            new_name='unit_price',
        ),
        migrations.AlterField(
            model_name='purchasemodel',
            name='purchase_date',
            field=models.DateField(null=True),
        ),
        migrations.AddField(
            model_name='purchasemodel',
            name='subtotal',
            field=models.FloatField(null=True),
        ),
        migrations.AddField(
            model_name='purchasemodel',
            name='total_amount',
            field=models.FloatField(null=True),
        ),
        migrations.AddField(
            model_name='purchasemodel',
            name='due_amount',
            field=models.FloatField(null=True),
        ),
        migrations.AddField(
            model_name='purchasemodel',
            name='created_at',
            field=models.DateField(auto_now_add=True, null=True),
        ),
        migrations.AddField(
            model_name='purchasemodel',
            name='updated_at',
            field=models.DateField(auto_now=True, null=True),
        ),
        migrations.AlterField(
            model_name='purchasemodel',
            name='purchased_by',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='purchases',
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
