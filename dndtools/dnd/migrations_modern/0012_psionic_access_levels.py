import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('dnd', '0011_item_creation_requirements'),
    ]

    operations = [
        migrations.AddField(
            model_name='psionicclasslevel',
            name='specialty',
            field=models.CharField(
                blank=True, default='', max_length=16,
                choices=[('Egoist', 'Egoist'), ('Kineticist', 'Kineticist'), ('Nomad', 'Nomad'),
                         ('Seer', 'Seer'), ('Shaper', 'Shaper'), ('Telepath', 'Telepath')],
            ),
        ),
        migrations.AddField(
            model_name='psionicclasslevel',
            name='power_points',
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddConstraint(
            model_name='psionicclasslevel',
            constraint=models.UniqueConstraint(fields=('power', 'character_class', 'specialty'),
                                               name='unique_psionic_class_access'),
        ),
        migrations.RemoveConstraint(
            model_name='psionicclasslevel',
            name='unique_psionic_class_level',
        ),
        migrations.CreateModel(
            name='PsionicMantleLevel',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False,
                                       verbose_name='ID')),
                ('mantle', models.CharField(
                    max_length=32,
                    choices=[('Elements', 'Elements'), ('Justice', 'Justice'), ('Magic', 'Magic'),
                             ('Natural World', 'Natural World'), ('Pain and Suffering', 'Pain and Suffering'),
                             ('Physical Power', 'Physical Power'), ('Time', 'Time')],
                )),
                ('level', models.PositiveSmallIntegerField()),
                ('power_points', models.PositiveSmallIntegerField(blank=True, null=True)),
                ('power', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE, related_name='mantle_levels',
                    to='dnd.psionicpowerdetail',
                )),
            ],
            options={
                'constraints': [
                    models.UniqueConstraint(fields=('power', 'mantle'), name='unique_psionic_mantle_access'),
                ],
            },
        ),
    ]
