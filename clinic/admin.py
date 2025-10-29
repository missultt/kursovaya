from django.contrib import admin
from .models import (User, Insurance, MedicalRecord, Allergy, Medication, Prescription,
                     Hospital, Hospitalization, DoctorProfile, Diagnosis, LabTest, Vaccination,
                     Procedure, Appointment, MessageGroup, Message, EmergencyContact, Subscription)

admin.site.register(User)
admin.site.register(Insurance)
admin.site.register(MedicalRecord)
admin.site.register(Allergy)
admin.site.register(Medication)
admin.site.register(Prescription)
admin.site.register(Hospital)
admin.site.register(Hospitalization)
admin.site.register(DoctorProfile)
admin.site.register(Diagnosis)
admin.site.register(LabTest)
admin.site.register(Vaccination)
admin.site.register(Procedure)
admin.site.register(Appointment)
admin.site.register(MessageGroup)
admin.site.register(Message)
admin.site.register(EmergencyContact)
admin.site.register(Subscription)
