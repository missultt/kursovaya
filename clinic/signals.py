from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def create_default_groups(sender, **kwargs):
    """
    Автоматически создаёт стандартные группы и назначает им права.
    Вызывается после каждой миграции.
    """
    groups_permissions = {
        'Doctor': [
            'add_prescription', 'change_prescription', 'delete_prescription', 'view_prescription',
            'add_appointment', 'change_appointment', 'delete_appointment', 'view_appointment',
            'add_diagnosis', 'change_diagnosis', 'delete_diagnosis', 'view_diagnosis',
            'view_user', 'change_medicalrecord', 'view_medicalrecord',
        ],
        'Nurse': [
            'view_user', 'view_hospitalstay', 'change_hospitalstay', 'view_appointment'
        ],
        'Patient': [
            'view_prescription', 'view_appointment', 'view_medicalrecord', 'change_user'
        ]
    }

    for group_name, permissions in groups_permissions.items():
        group, created = Group.objects.get_or_create(name=group_name)
        if created:
            print(f"✅ Created group: {group_name}")

        for perm_code in permissions:
            try:
                perm = Permission.objects.get(codename=perm_code)
                group.permissions.add(perm)
            except Permission.DoesNotExist:
                print(f"⚠️ Permission not found: {perm_code}")
        group.save()
