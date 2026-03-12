from django.db import models
from django.contrib.auth.models import User

class ServiceCategory(models.Model):
    category_name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.category_name

class Office(models.Model):
    office_name = models.CharField(max_length=255, default='')
    office_code = models.CharField(max_length=50, unique=True, null=True, blank=True)
    address = models.TextField(blank=True, default='')
    district = models.CharField(max_length=255, blank=True, default='')
    state = models.CharField(max_length=255, blank=True, default='')
    pincode = models.CharField(max_length=20, blank=True, default='')
    contact_number = models.CharField(max_length=50, blank=True, default='')
    email = models.EmailField(blank=True, null=True)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    total_tokens_per_day = models.IntegerField(default=0)
    morning_token_limit = models.IntegerField(default=0)
    evening_token_limit = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    services = models.ManyToManyField(ServiceCategory, blank=True, related_name='offices')

    def __str__(self):
        return f"{self.office_name} ({self.office_code})"

class StaffMember(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    office = models.ForeignKey(Office, on_delete=models.CASCADE, related_name='staff_members')
    service = models.ForeignKey(ServiceCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_members')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.office.office_name}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"Profile of {self.user.username}"

class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    service = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.service.name} on {self.appointment_date}"

class Notification(models.Model):
    TYPE_CHOICES = (
        ('announcement', 'Announcement'),
        ('reminder', 'Reminder'),
    )
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='announcement')
    title = models.CharField(max_length=255)
    message = models.TextField()
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications', help_text="Leave blank to send to all users")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Complaint(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    subject = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Complaint: {self.subject} by {self.user.username}"
