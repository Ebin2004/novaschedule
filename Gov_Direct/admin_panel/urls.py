from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    
    # Office
    path('offices/', views.OfficeListView.as_view(), name='office_list'),
    path('offices/add/', views.OfficeCreateView.as_view(), name='office_add'),
    path('offices/<int:pk>/', views.OfficeDetailView.as_view(), name='office_detail'),
    path('offices/<int:pk>/edit/', views.OfficeUpdateView.as_view(), name='office_edit'),
    path('offices/<int:pk>/delete/', views.OfficeDeleteView.as_view(), name='office_delete'),

    # Service
    path('services/', views.ServiceListView.as_view(), name='service_list'),
    path('services/add/', views.ServiceCreateView.as_view(), name='service_add'),
    path('services/<int:pk>/', views.ServiceDetailView.as_view(), name='service_detail'),
    path('services/<int:pk>/edit/', views.ServiceUpdateView.as_view(), name='service_edit'),
    path('services/<int:pk>/delete/', views.ServiceDeleteView.as_view(), name='service_delete'),

    # Users
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/<int:pk>/toggle-status/', views.user_toggle_status, name='user_toggle_status'),
    path('users/<int:pk>/history/', views.user_visit_history, name='user_visit_history'),

    # Appointments
    path('appointments/', views.AppointmentListView.as_view(), name='appointment_list'),
    path('appointments/<int:pk>/<str:action>/', views.appointment_action, name='appointment_action'),

    # Notifications
    path('notifications/', views.NotificationListView.as_view(), name='notification_list'),
    path('notifications/send/', views.NotificationCreateView.as_view(), name='notification_send'),

    # Complaints
    path('complaints/', views.ComplaintListView.as_view(), name='complaint_list'),
    path('complaints/<int:pk>/respond/', views.ComplaintRespondView.as_view(), name='complaint_respond'),

    # Reports
    path('reports/', views.report_dashboard_view, name='reports_dashboard'),

    # Staff Management
    path('staff/', views.StaffMemberListView.as_view(), name='staff_list'),
    path('staff/add/', views.StaffMemberCreateView.as_view(), name='staff_add'),
    path('staff/<int:pk>/delete/', views.StaffMemberDeleteView.as_view(), name='staff_delete'),
]
