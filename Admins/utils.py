from .models import AdminAuditLog, AppSettings

def log_admin_action(admin, action, description):
    AdminAuditLog.objects.create(
        admin=admin,
        action=action,
        description=description
    )

def get_app_settings():
    settings, _ = AppSettings.objects.get_or_create(id=1)
    return settings
