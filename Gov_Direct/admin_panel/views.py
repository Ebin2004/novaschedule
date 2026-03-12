from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, View
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from django.db.models import Count, Q
from datetime import date
from .models import Office, ServiceCategory, UserProfile, Appointment, Notification, Complaint, StaffMember

# Helper to check if user is admin
def is_admin(user):
    return user.is_authenticated and user.is_superuser

admin_required = user_passes_test(is_admin)

@admin_required
def dashboard_view(request):
    today = date.today()
    context = {
        'total_users': User.objects.count(),
        'total_offices': Office.objects.count(),
        'total_appointments_today': Appointment.objects.filter(appointment_date=today).count(),
        'pending_complaints': Complaint.objects.filter(status='pending').count(),
    }
    return render(request, 'admin_panel/dashboard.html', context)

# Office Management
@method_decorator(admin_required, name='dispatch')
class OfficeListView(ListView):
    model = Office
    template_name = 'admin_panel/office_list.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(
                Q(office_name__icontains=q) |
                Q(office_code__icontains=q) |
                Q(district__icontains=q) |
                Q(state__icontains=q) |
                Q(address__icontains=q) |
                Q(services__category_name__icontains=q)
            ).distinct()
        return queryset

@method_decorator(admin_required, name='dispatch')
class OfficeDetailView(DetailView):
    model = Office
    template_name = 'admin_panel/office_detail.html'
    context_object_name = 'office'

@method_decorator(admin_required, name='dispatch')
class OfficeCreateView(CreateView):
    model = Office
    fields = ['office_name', 'office_code', 'address', 'district', 'state', 'pincode', 'contact_number', 'email', 'opening_time', 'closing_time', 'total_tokens_per_day', 'morning_token_limit', 'evening_token_limit', 'is_active']
    template_name = 'admin_panel/office_form.html'
    success_url = reverse_lazy('office_list')

@method_decorator(admin_required, name='dispatch')
class OfficeUpdateView(UpdateView):
    model = Office
    fields = ['office_name', 'office_code', 'address', 'district', 'state', 'pincode', 'contact_number', 'email', 'opening_time', 'closing_time', 'total_tokens_per_day', 'morning_token_limit', 'evening_token_limit', 'is_active']
    template_name = 'admin_panel/office_form.html'
    success_url = reverse_lazy('office_list')

@method_decorator(admin_required, name='dispatch')
class OfficeDeleteView(DeleteView):
    model = Office
    template_name = 'admin_panel/office_confirm_delete.html'
    success_url = reverse_lazy('office_list')

# Service Management
@method_decorator(admin_required, name='dispatch')
class ServiceListView(ListView):
    model = ServiceCategory
    template_name = 'admin_panel/service_list.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(
                Q(category_name__icontains=q) |
                Q(offices__office_name__icontains=q) |
                Q(offices__office_code__icontains=q) |
                Q(offices__district__icontains=q) |
                Q(offices__state__icontains=q) |
                Q(offices__address__icontains=q)
            ).distinct()
        return queryset

@method_decorator(admin_required, name='dispatch')
class ServiceDetailView(DetailView):
    model = ServiceCategory
    template_name = 'admin_panel/service_detail.html'
    context_object_name = 'service'

from .forms import ServiceCreationForm

@method_decorator(admin_required, name='dispatch')
class ServiceCreateView(CreateView):
    model = ServiceCategory
    form_class = ServiceCreationForm
    template_name = 'admin_panel/service_form.html'
    success_url = reverse_lazy('service_list')

@method_decorator(admin_required, name='dispatch')
class ServiceUpdateView(UpdateView):
    model = ServiceCategory
    fields = ['category_name', 'description', 'is_active']
    template_name = 'admin_panel/service_form.html'
    success_url = reverse_lazy('service_list')

@method_decorator(admin_required, name='dispatch')
class ServiceDeleteView(DeleteView):
    model = ServiceCategory
    template_name = 'admin_panel/service_confirm_delete.html'
    success_url = reverse_lazy('service_list')

# User Management
@method_decorator(admin_required, name='dispatch')
class UserListView(ListView):
    model = User
    template_name = 'admin_panel/user_list.html'

@admin_required
def user_toggle_status(request, pk):
    user = get_object_or_404(User, pk=pk)
    if not user.is_superuser:
        user.is_active = not user.is_active
        user.save()
    return redirect('user_list')

@admin_required
def user_visit_history(request, pk):
    user = get_object_or_404(User, pk=pk)
    appointments = Appointment.objects.filter(user=user).order_by('-appointment_date')
    return render(request, 'admin_panel/user_visit_history.html', {'target_user': user, 'appointments': appointments})

# Appointment Management
@method_decorator(admin_required, name='dispatch')
class AppointmentListView(ListView):
    model = Appointment
    template_name = 'admin_panel/appointment_list.html'
    ordering = ['-appointment_date', '-created_at']

@admin_required
def appointment_action(request, pk, action):
    apt = get_object_or_404(Appointment, pk=pk)
    if action in dict(Appointment.STATUS_CHOICES).keys():
        apt.status = action
        apt.save()
    return redirect('appointment_list')

# Notification Management
from .forms import NotificationCreationForm

@method_decorator(admin_required, name='dispatch')
class NotificationCreateView(CreateView):
    model = Notification
    form_class = NotificationCreationForm
    template_name = 'admin_panel/notification_form.html'
    success_url = reverse_lazy('dashboard')

@method_decorator(admin_required, name='dispatch')
class NotificationListView(ListView):
    model = Notification
    template_name = 'admin_panel/notification_list.html'

# Complaint Handling
@method_decorator(admin_required, name='dispatch')
class ComplaintListView(ListView):
    model = Complaint
    template_name = 'admin_panel/complaint_list.html'
    ordering = ['-created_at']

@method_decorator(admin_required, name='dispatch')
class ComplaintRespondView(UpdateView):
    model = Complaint
    fields = ['status', 'admin_response']
    template_name = 'admin_panel/complaint_form.html'
    success_url = reverse_lazy('complaint_list')

# Reports & Analytics
from datetime import timedelta

@admin_required
def report_dashboard_view(request):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    daily_appointments = Appointment.objects.filter(appointment_date=today).count()
    weekly_appointments = Appointment.objects.filter(appointment_date__gte=week_start).count()
    monthly_appointments = Appointment.objects.filter(appointment_date__gte=month_start).count()

    context = {
        'daily_appointments': daily_appointments,
        'weekly_appointments': weekly_appointments,
        'monthly_appointments': monthly_appointments,
        'total_complaints_resolved': Complaint.objects.filter(status='resolved').count(),
        'total_users_active': User.objects.filter(is_active=True).count(),
    }
    return render(request, 'admin_panel/reports.html', context)

# Staff Management
@method_decorator(admin_required, name='dispatch')
class StaffMemberListView(ListView):
    model = StaffMember
    template_name = 'admin_panel/staff_list.html'

@method_decorator(admin_required, name='dispatch')
class StaffMemberCreateView(CreateView):
    model = StaffMember
    fields = ['user', 'office', 'service', 'is_active']
    template_name = 'admin_panel/staff_form.html'
    success_url = reverse_lazy('staff_list')

@method_decorator(admin_required, name='dispatch')
class StaffMemberDeleteView(DeleteView):
    model = StaffMember
    template_name = 'admin_panel/staff_confirm_delete.html'
    success_url = reverse_lazy('staff_list')
