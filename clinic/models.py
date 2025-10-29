from datetime import timedelta

from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser, Group

# Custom user extending AbstractUser so we can store patients, doctors and staff together
from django.utils import timezone


class User(AbstractUser):
    middle_name = models.CharField('Отчество', max_length=150, blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    image = models.ImageField('Изображение', upload_to='users/', blank=True, null=True)
    date_of_birth = models.DateField('Дата рождения', blank=True, null=True)
    medical_information = models.OneToOneField(
        'MedicalInformation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user'
    )
    # link to medical card is one-to-one (optional)
    # medical_record relation defined below as OneToOneField in MedicalRecord

    def all_patients(self):
        """
        Возвращает всех пациентов, которых может видеть текущий пользователь:
        - Врач видит всех своих пациентов (по приёмам)
        - Медсестра видит всех пациентов в своём госпитале
        - Администратор видит всех пациентов
        - Пациент видит только самого себя
        """
        # Админ — видит всех пациентов
        if self.is_superuser:
            return User.objects.filter(is_patient=True)

        # Врач — видит всех пациентов, у которых у него приём
        elif self.is_doctor:
            patient_ids = Appointment.objects.filter(doctor=self).values_list('patient_id', flat=True)
            return User.objects.filter(id__in=patient_ids)

        # Медсестра — видит всех пациентов в своём госпитале
        elif self.is_nurse():
            hospital = self.hospital()
            if hospital:
                patient_ids = HospitalStay.objects.filter(
                    hospital=hospital, discharge__isnull=True
                ).values_list('patient_id', flat=True)
                return User.objects.filter(id__in=patient_ids)
            return User.objects.none()

        # Пациент — видит только себя
        elif self.is_patient:
            return User.objects.filter(id=self.id)

        # Остальные (например, техподдержка)
        return User.objects.none()

    def can_edit_user(self, user):
        return (
                user == self
                or self.is_superuser
                or (user.is_patient() and self.is_doctor())
                or (self.is_nurse() and self.hospital() == user.hospital())
        )

    def active_patients(self):
        """
        Возвращает всех активных пациентов, связанных с тем же госпиталем, что и пользователь.
        """
        return User.objects.filter(
            groups__name='Patient',
            is_active=True,
            hospitalizations__hospital=self.hospital()
        ).distinct()

    def can_add_prescription(self):
        return self.is_superuser or self.is_doctor()

    def latest_messages(self):
        return self.sent_messages.order_by('-date')

    def unread_message_count(self):
        return Message.objects.filter(group__members__pk=self.pk) \
            .exclude(read_members__pk=self.pk) \
            .distinct().count()

    def schedule(self):
        """
        :return: All appointments for which this person is needed.
        """
        if self.is_superuser:
            return Appointment.objects
        elif self.is_doctor():
            # Doctors see all appointments for which they are needed.
            return Appointment.objects.filter(doctor=self)
        # Patients see all appointments
        return Appointment.objects.filter(patient=self)

    def upcoming_appointments(self):
        now = timezone.now()
        start_week = now - timedelta(days=now.weekday())
        end_week = start_week + timedelta(days=7)
        return self.schedule().filter(datetime__range=[start_week, end_week])

    def is_patient(self):
        """
        :return: True if the user belongs to the Patient group.
        """
        return self.is_in_group("Patient")

    def is_nurse(self):
        """
        :return: True if the user belongs to the Nurse group.
        """
        return self.is_in_group("Nurse")

    def is_doctor(self):
        """
        :return: True if the user belongs to the Doctor group.
        """
        return self.is_in_group("Doctor")

    def is_in_group(self, group_name):
        """
        :param group_name: The group within which to check membership.
        :return: True if the user is a member of the group provided.
        """
        try:
            return (Group.objects.get(name=group_name)
                    .user_set.filter(pk=self.pk).exists())
        except ValueError:
            return False

    def group(self):
        return self.groups.first()

    def is_free(self, date, duration):
        """
        Checks the user's schedule for a given date and duration to see if
        the user does not have an appointment at that time.
        :param date:
        :param duration:
        :return:
        """
        schedule = self.schedule().all()
        end = date + timedelta(minutes=duration)
        for appointment in schedule:
            # If the dates intersect (meaning one starts while the other is
            # in progress) then the person is not free at the provided date
            # and time.
            if (date <= appointment.date <= end or
                    appointment.date <= date <= appointment.end()):
                return False
        return True

    def active_prescriptions(self):
        return self.prescriptions.filter(active=True)

    def json_object(self):
        json = {
            'name': self.get_full_name(),
            'email': self.email,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'phone': self.phone,
        }
        if self.hospital():
            json['hospital'] = self.hospital().name
        if self.medical_information:
            json['medical_information'] = self.medical_information.json_object()
        if hasattr(self, 'emergency_contact') and self.emergency_contact:
            json['emergency_contact'] = self.emergency_contact.json_object()
        if self.prescriptions.exists():
            json['prescriptions'] = [p.json_object() for p in self.prescriptions.all()]
        if self.schedule().exists():
            json['appointments'] = [a.json_object() for a in self.schedule().all()]
        return json

    def hospital(self):
        stay = self.hospitalizations.filter(discharged__isnull=True).first()
        if stay:
            return stay.hospital
        if hasattr(self, 'doctor_profile') and self.doctor_profile.hospital:
            return self.doctor_profile.hospital
        return None


class Insurance(models.Model):
    policy_number = models.CharField('Номер полиса', max_length=100, unique=True)
    company = models.CharField('Страховая компания', max_length=255)

    def __str__(self):
        return f"{self.company} — {self.policy_number[:10]}"


class MedicalRecord(models.Model):
    user = models.OneToOneField(User, related_name='medical_record', on_delete=models.CASCADE)
    gender = models.CharField('Пол', max_length=10, blank=True)
    allergies = models.ManyToManyField('Allergy', blank=True, related_name='medical_records')
    family_history = models.TextField('Семейная история', blank=True)
    extra_info = models.TextField('Доп. информация', blank=True)
    insurance = models.ForeignKey(Insurance, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"MedicalRecord: {self.user.get_full_name()}"


class Allergy(models.Model):
    type = models.CharField('Тип аллергии', max_length=100)
    symptoms = models.TextField('Симптомы', blank=True)
    severity = models.CharField('Степень тяжести', max_length=50, blank=True)
    diagnosed_date = models.DateField('Дата диагностики', null=True, blank=True)

    def __str__(self):
        return self.type


class Medication(models.Model):
    name = models.CharField('Название', max_length=200)
    dosage = models.CharField('Дозировка', max_length=100, blank=True)

    def __str__(self):
        return f"{self.name} ({self.dosage})"


class Prescription(models.Model):
    name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=255)
    directions = models.TextField()
    prescribed = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='prescriptions'
    )

    def __str__(self):
        return f"{self.name} ({self.dosage})"


class Hospital(models.Model):
    name = models.CharField('Название больницы', max_length=255)
    address = models.CharField('Адрес', max_length=255, blank=True)
    city = models.CharField('Город', max_length=100, blank=True)
    region = models.CharField('Область', max_length=100, blank=True)
    postal_code = models.CharField('Почтовый индекс', max_length=20, blank=True)

    def __str__(self):
        return self.name

    def admit(self, patient):
        """Помещает пациента в больницу (создает HospitalStay)."""
        from django.utils import timezone
        stay = HospitalStay.objects.create(
            patient=patient,
            hospital=self,
            admission=timezone.now()
        )
        return stay

    def users_in_group(self, group_name):
        return list({stay.patient for stay in
                     HospitalStay.objects
                    .filter(hospital=self, patient__groups__name=group_name)
                    .distinct()
                    .order_by('patient__first_name', 'patient__last_name')
                    .all()})


class Hospitalization(models.Model):
    patient = models.ForeignKey(User, related_name='hospitalizations', on_delete=models.CASCADE)
    hospital = models.ForeignKey(Hospital, related_name='hospitalizations', on_delete=models.SET_NULL, null=True)
    admitted = models.DateField('Дата поступления', null=True, blank=True)
    discharged = models.DateField('Дата выписки', null=True, blank=True)

    def __str__(self):
        return f"Hospitalization: {self.patient.get_full_name()} in {self.hospital}"


class DoctorProfile(models.Model):
    user = models.OneToOneField(User, related_name='doctor_profile', on_delete=models.CASCADE)
    position = models.CharField('Должность', max_length=150, blank=True)
    hospital = models.ForeignKey(Hospital, related_name='doctors', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name()}"


class Diagnosis(models.Model):
    set_date = models.DateField('Дата постановки', auto_now_add=True)
    symptoms = models.TextField('Симптомы', blank=True)
    severity = models.CharField('Степень тяжести', max_length=50, blank=True)
    diagnosis_date = models.DateField('Дата диагностики', null=True, blank=True)
    treatment = models.TextField('Лечение', blank=True)

    def __str__(self):
        return f"Diagnosis {self.id} ({self.severity})"


class LabTest(models.Model):
    test_type = models.CharField('Тип анализа', max_length=200)
    date_taken = models.DateField('Дата сдачи', null=True, blank=True)
    norm = models.CharField('Норма', max_length=200, blank=True)
    result = models.TextField('Результат', blank=True)

    def __str__(self):
        return f"{self.test_type} — {self.date_taken}"


class Vaccination(models.Model):
    vaccine = models.CharField('Вакцина', max_length=200)
    date = models.DateField('Дата', null=True, blank=True)

    def __str__(self):
        return f"{self.vaccine} ({self.date})"


class Procedure(models.Model):
    type = models.CharField('Тип процедуры', max_length=200)
    date = models.DateField('Дата', null=True, blank=True)
    result = models.TextField('Результат', blank=True)
    equipment = models.CharField('Оборудование', max_length=200, blank=True)

    def __str__(self):
        return f"{self.type} — {self.date}"


class Appointment(models.Model):
    datetime = models.DateTimeField('Дата и время приема')
    duration_minutes = models.PositiveIntegerField('Длительность в минутах', default=30)

    diagnosis = models.ForeignKey('Diagnosis', null=True, blank=True, on_delete=models.SET_NULL)
    vaccination = models.ForeignKey('Vaccination', null=True, blank=True, on_delete=models.SET_NULL)
    prescription = models.ForeignKey('Prescription', null=True, blank=True, on_delete=models.SET_NULL)
    lab_test = models.ForeignKey('LabTest', null=True, blank=True, on_delete=models.SET_NULL)
    patient = models.ForeignKey('User', related_name='appointments', on_delete=models.CASCADE)
    doctor = models.ForeignKey('User', related_name='appointments_as_doctor', on_delete=models.SET_NULL, null=True)

    def __init__(self, *args, **kwargs):
        if 'date' in kwargs and 'datetime' not in kwargs:
            kwargs['datetime'] = kwargs.pop('date')
        if 'duration' in kwargs and 'duration_minutes' not in kwargs:
            kwargs['duration_minutes'] = kwargs.pop('duration')
        super().__init__(*args, **kwargs)

    def __str__(self):
        return f"Appointment {self.id}: {self.patient.get_full_name()} with {self.doctor.get_full_name() if self.doctor else 'TBD'} at {self.datetime}"

    @property
    def date(self):
        return self.datetime

    @property
    def duration(self):
        return self.duration_minutes

    def end(self):
        return self.datetime + timedelta(minutes=self.duration_minutes)


class MessageGroup(models.Model):
    name = models.CharField('Имя', max_length=100)
    members = models.ManyToManyField('User', related_name='message_groups', blank=True)

    def __str__(self):
        return self.name

    def latest_message(self):
        if self.messages.count() == 0:
            return None
        return self.messages.order_by('-date').first()

    def combined_names(self, full=False):
        names_count = self.members.count()
        extras = names_count - 3
        members = self.members.all()
        if not full:
            members = members[:3]
        names = ", ".join([m.get_full_name() for m in members])
        if extras > 0 and not full:
            names += " and %d other%s" % (extras, "" if extras == 1 else "s")
        return names


class Message(models.Model):
    sender = models.ForeignKey('User', related_name='sent_messages', on_delete=models.CASCADE)
    group = models.ForeignKey(MessageGroup, related_name='messages', on_delete=models.CASCADE, null=True, blank=True)
    body = models.TextField()
    date = models.DateTimeField()
    read_members = models.ManyToManyField('User', related_name='read_messages', blank=True)

    def __str__(self):
        return f"Message by {self.sender} at {self.date}"


class EmergencyContact(models.Model):
    patient = models.ForeignKey(User, related_name='emergency_contacts', on_delete=models.CASCADE)
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    phone = models.CharField('Телефон', max_length=20)
    relationship = models.CharField('Родство', max_length=50, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} — {self.phone}"


class Subscription(models.Model):
    email = models.EmailField('Email', unique=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class Contact(models.Model):
    first_name = models.CharField(max_length=200)
    last_name = models.CharField(max_length=200)
    email = models.CharField(max_length=200)
    phone = models.IntegerField(null=True, blank=True)
    message = models.TextField()

    def __str__(self):
        """Unicode representation of Subscription."""
        return "{0} for {1}".format(self.first_name, self.last_name)


class HospitalStay(models.Model):
    patient = models.ForeignKey('User', on_delete=models.CASCADE, related_name='hospital_stays')
    hospital = models.ForeignKey('Hospital', on_delete=models.CASCADE, related_name='stays')
    admission = models.DateTimeField('Дата поступления')
    discharge = models.DateTimeField('Дата выписки', null=True, blank=True)

    def __str__(self):
        return f"{self.patient.get_full_name()} — {self.hospital.name}"


class MedicalInformation(models.Model):
    SEX_CHOICES = [
        ('Female', 'Female'),
        ('Male', 'Male'),
        ('Intersex', 'Intersex'),
    ]

    sex = models.CharField(max_length=50, choices=SEX_CHOICES, null=True, blank=True)
    insurance = models.ForeignKey('Insurance', on_delete=models.SET_NULL, null=True, blank=True)
    medications = models.CharField(max_length=200, null=True, blank=True)
    allergies = models.CharField(max_length=200, null=True, blank=True)
    medical_conditions = models.CharField(max_length=200, null=True, blank=True)
    family_history = models.CharField(max_length=200, null=True, blank=True)
    additional_info = models.CharField(max_length=400, null=True, blank=True)

    def __str__(self):
        return f"Medical Info ({self.sex or 'Unknown'}) — {self.insurance or 'No insurance'}"

    def json_object(self):
        return {
            'sex': self.sex,
            'insurance': {
                'company': self.insurance.company if self.insurance else None,
                'policy_number': self.insurance.policy_number if self.insurance else None,
            },
            'medications': self.medications,
            'allergies': self.allergies,
            'medical_conditions': self.medical_conditions,
            'family_history': self.family_history,
            'additional_info': self.additional_info,
        }

    def __repr__(self):
        return (("Sex: {0}, Insurance: {1}, Medications: {2}, Allergies: {3}, " +
                 "Medical Conditions: {4}, Family History: {5}," +
                 " Additional Info: {6}").format(
            self.sex, repr(self.insurance), self.medications,
            self.allergies, self.medical_conditions,
            self.family_history, self.additional_info
        ))

    def __str__(self):
        return "{0} is {1} of him/her".format(self.sex, self.insurance)