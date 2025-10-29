# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations
import django.utils.timezone
import django.db.models.deletion
import django.contrib.auth.models
from django.conf import settings
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0006_require_contenttypes_0002'),
    ]

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('password', models.CharField(verbose_name='password', max_length=128)),
                ('last_login', models.DateTimeField(verbose_name='last login', blank=True, null=True)),
                ('is_superuser', models.BooleanField(verbose_name='superuser status', default=False, help_text='Designates that this user has all permissions without explicitly assigning them.')),
                ('username', models.CharField(verbose_name='username', max_length=30, unique=True, help_text='Required. 30 characters or fewer. Letters, digits and @/./+/-/_ only.', validators=[django.core.validators.RegexValidator('^[\\w.@+-]+$', 'Enter a valid username. This value may contain only letters, numbers and @/./+/-/_ characters.', 'invalid')], error_messages={'unique': 'A user with that username already exists.'})),
                ('first_name', models.CharField(verbose_name='first name', max_length=30, blank=True)),
                ('last_name', models.CharField(verbose_name='last name', max_length=30, blank=True)),
                ('email', models.EmailField(verbose_name='email address', max_length=254, blank=True)),
                ('is_staff', models.BooleanField(verbose_name='staff status', default=False, help_text='Designates whether the user can log into this admin site.')),
                ('is_active', models.BooleanField(verbose_name='active', default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.')),
                ('date_joined', models.DateTimeField(verbose_name='date joined', default=django.utils.timezone.now)),
                ('middle_name', models.CharField(verbose_name='Отчество', max_length=150, blank=True)),
                ('phone', models.CharField(verbose_name='Телефон', max_length=20, blank=True)),
                ('image', models.ImageField(verbose_name='Изображение', blank=True, null=True, upload_to='users/')),
                ('date_of_birth', models.DateField(verbose_name='Дата рождения', blank=True, null=True)),
                ('groups', models.ManyToManyField(verbose_name='groups', blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.Group')),
            ],
            options={
                'verbose_name': 'user',
                'verbose_name_plural': 'users',
                'abstract': False,
            },
            managers=[
                ('objects', django.contrib.auth.models.UserManager()),
            ],
        ),
        migrations.CreateModel(
            name='Allergy',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('type', models.CharField(verbose_name='Тип аллергии', max_length=100)),
                ('symptoms', models.TextField(verbose_name='Симптомы', blank=True)),
                ('severity', models.CharField(verbose_name='Степень тяжести', max_length=50, blank=True)),
                ('diagnosed_date', models.DateField(verbose_name='Дата диагностики', blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='Appointment',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('datetime', models.DateTimeField(verbose_name='Дата и время приема')),
                ('duration_minutes', models.PositiveIntegerField(verbose_name='Длительность в минутах', default=30)),
            ],
        ),
        migrations.CreateModel(
            name='Contact',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('first_name', models.CharField(max_length=200)),
                ('last_name', models.CharField(max_length=200)),
                ('email', models.CharField(max_length=200)),
                ('phone', models.IntegerField(blank=True, null=True)),
                ('message', models.TextField()),
            ],
        ),
        migrations.CreateModel(
            name='Diagnosis',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('set_date', models.DateField(verbose_name='Дата постановки', auto_now_add=True)),
                ('symptoms', models.TextField(verbose_name='Симптомы', blank=True)),
                ('severity', models.CharField(verbose_name='Степень тяжести', max_length=50, blank=True)),
                ('diagnosis_date', models.DateField(verbose_name='Дата диагностики', blank=True, null=True)),
                ('treatment', models.TextField(verbose_name='Лечение', blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='DoctorProfile',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('position', models.CharField(verbose_name='Должность', max_length=150, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='EmergencyContact',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('first_name', models.CharField(verbose_name='Имя', max_length=100)),
                ('last_name', models.CharField(verbose_name='Фамилия', max_length=100)),
                ('phone', models.CharField(verbose_name='Телефон', max_length=20)),
                ('relationship', models.CharField(verbose_name='Родство', max_length=50, blank=True)),
                ('patient', models.ForeignKey(related_name='emergency_contacts', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Hospital',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('name', models.CharField(verbose_name='Название больницы', max_length=255)),
                ('address', models.CharField(verbose_name='Адрес', max_length=255, blank=True)),
                ('city', models.CharField(verbose_name='Город', max_length=100, blank=True)),
                ('region', models.CharField(verbose_name='Область', max_length=100, blank=True)),
                ('postal_code', models.CharField(verbose_name='Почтовый индекс', max_length=20, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='Hospitalization',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('admitted', models.DateField(verbose_name='Дата поступления', blank=True, null=True)),
                ('discharged', models.DateField(verbose_name='Дата выписки', blank=True, null=True)),
                ('hospital', models.ForeignKey(null=True, related_name='hospitalizations', on_delete=django.db.models.deletion.SET_NULL, to='clinic.Hospital')),
                ('patient', models.ForeignKey(related_name='hospitalizations', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='HospitalStay',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('admission', models.DateTimeField(verbose_name='Дата поступления')),
                ('discharge', models.DateTimeField(verbose_name='Дата выписки', blank=True, null=True)),
                ('hospital', models.ForeignKey(related_name='stays', to='clinic.Hospital')),
                ('patient', models.ForeignKey(related_name='hospital_stays', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Insurance',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('policy_number', models.CharField(verbose_name='Номер полиса', max_length=100, unique=True)),
                ('company', models.CharField(verbose_name='Страховая компания', max_length=255)),
            ],
        ),
        migrations.CreateModel(
            name='LabTest',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('test_type', models.CharField(verbose_name='Тип анализа', max_length=200)),
                ('date_taken', models.DateField(verbose_name='Дата сдачи', blank=True, null=True)),
                ('norm', models.CharField(verbose_name='Норма', max_length=200, blank=True)),
                ('result', models.TextField(verbose_name='Результат', blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='MedicalInformation',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('sex', models.CharField(max_length=50, blank=True, null=True, choices=[('Female', 'Female'), ('Male', 'Male'), ('Intersex', 'Intersex')])),
                ('medications', models.CharField(max_length=200, blank=True, null=True)),
                ('allergies', models.CharField(max_length=200, blank=True, null=True)),
                ('medical_conditions', models.CharField(max_length=200, blank=True, null=True)),
                ('family_history', models.CharField(max_length=200, blank=True, null=True)),
                ('additional_info', models.CharField(max_length=400, blank=True, null=True)),
                ('insurance', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='clinic.Insurance')),
            ],
        ),
        migrations.CreateModel(
            name='MedicalRecord',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('gender', models.CharField(verbose_name='Пол', max_length=10, blank=True)),
                ('family_history', models.TextField(verbose_name='Семейная история', blank=True)),
                ('extra_info', models.TextField(verbose_name='Доп. информация', blank=True)),
                ('allergies', models.ManyToManyField(blank=True, related_name='medical_records', to='clinic.Allergy')),
                ('insurance', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='clinic.Insurance')),
                ('user', models.OneToOneField(related_name='medical_record', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Medication',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('name', models.CharField(verbose_name='Название', max_length=200)),
                ('dosage', models.CharField(verbose_name='Дозировка', max_length=100, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='Message',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('body', models.TextField()),
                ('date', models.DateTimeField()),
            ],
        ),
        migrations.CreateModel(
            name='MessageGroup',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('name', models.CharField(verbose_name='Имя', max_length=100)),
                ('members', models.ManyToManyField(blank=True, related_name='message_groups', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Prescription',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('name', models.CharField(max_length=255)),
                ('dosage', models.CharField(max_length=255)),
                ('directions', models.TextField()),
                ('prescribed', models.DateTimeField(auto_now_add=True)),
                ('active', models.BooleanField(default=True)),
                ('patient', models.ForeignKey(related_name='prescriptions', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Procedure',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('type', models.CharField(verbose_name='Тип процедуры', max_length=200)),
                ('date', models.DateField(verbose_name='Дата', blank=True, null=True)),
                ('result', models.TextField(verbose_name='Результат', blank=True)),
                ('equipment', models.CharField(verbose_name='Оборудование', max_length=200, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='Subscription',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('email', models.EmailField(verbose_name='Email', max_length=254, unique=True)),
                ('created', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name='Vaccination',
            fields=[
                ('id', models.AutoField(verbose_name='ID', primary_key=True, serialize=False, auto_created=True)),
                ('vaccine', models.CharField(verbose_name='Вакцина', max_length=200)),
                ('date', models.DateField(verbose_name='Дата', blank=True, null=True)),
            ],
        ),
        migrations.AddField(
            model_name='message',
            name='group',
            field=models.ForeignKey(blank=True, null=True, related_name='messages', to='clinic.MessageGroup'),
        ),
        migrations.AddField(
            model_name='message',
            name='read_members',
            field=models.ManyToManyField(blank=True, related_name='read_messages', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='message',
            name='sender',
            field=models.ForeignKey(related_name='sent_messages', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='doctorprofile',
            name='hospital',
            field=models.ForeignKey(blank=True, null=True, related_name='doctors', on_delete=django.db.models.deletion.SET_NULL, to='clinic.Hospital'),
        ),
        migrations.AddField(
            model_name='doctorprofile',
            name='user',
            field=models.OneToOneField(related_name='doctor_profile', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='appointment',
            name='diagnosis',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='clinic.Diagnosis'),
        ),
        migrations.AddField(
            model_name='appointment',
            name='doctor',
            field=models.ForeignKey(null=True, related_name='appointments_as_doctor', on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='appointment',
            name='lab_test',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='clinic.LabTest'),
        ),
        migrations.AddField(
            model_name='appointment',
            name='patient',
            field=models.ForeignKey(related_name='appointments', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='appointment',
            name='prescription',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='clinic.Prescription'),
        ),
        migrations.AddField(
            model_name='appointment',
            name='vaccination',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='clinic.Vaccination'),
        ),
        migrations.AddField(
            model_name='user',
            name='medical_information',
            field=models.OneToOneField(blank=True, null=True, related_name='user', on_delete=django.db.models.deletion.SET_NULL, to='clinic.MedicalInformation'),
        ),
        migrations.AddField(
            model_name='user',
            name='user_permissions',
            field=models.ManyToManyField(verbose_name='user permissions', blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.Permission'),
        ),
    ]
