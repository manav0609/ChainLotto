from django.urls import path
from Admins.views import *

urlpatterns = [
    path('adminhome/', adminhome, name='adminhome'),
    path('admin_update_userstatus/<int:user_id>/', admin_update_userstatus, name='admin_update_userstatus'),
    path("create-lottery/", create_lottery_round, name="create_lottery"),
    path("manage-lotteries/", manage_lotteries, name="manage_lotteries"),
    path("update-lottery/<int:lottery_id>/<str:new_status>/",update_lottery_status,name="update_lottery_status",),
    path("lottery/<int:lottery_id>/tickets/",view_lottery_tickets,name="view_lottery_tickets"),
    path("delete-lottery/<int:lottery_id>/",delete_lottery,name="delete_lottery"),
    path("trigger-winner/<int:lottery_id>/",trigger_winner,name="trigger_winner"),
    path("distribute-prize/<int:lottery_id>/",distribute_prize,name="distribute_prize"),
    path("dashboard/", admin_dashboard, name="admin_dashboard"),
    path("treasury/", treasury_view, name="treasury_view"),
    path("analytics/", analytics_report, name="analytics_report"),
    path("audit-logs/", audit_logs, name="audit_logs"),
    path("app-settings/", app_settings_view, name="app_settings"),
    path("fraud-monitoring/", fraud_monitoring, name="fraud_monitoring"),
    path("smart_contract_management/",smart_contract_management,name="smart_contract_management"),

]