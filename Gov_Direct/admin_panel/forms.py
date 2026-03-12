from django import forms
from django.contrib.auth.models import User
from .models import ServiceCategory, Office, StaffMember

class ServiceCreationForm(forms.ModelForm):
    office = forms.ModelChoiceField(
        queryset=Office.objects.all(),
        label="Assign to Office",
        empty_label="Select an Office"
    )
    staff_name = forms.CharField(max_length=150, label="Staff Full Name", required=True)
    staff_email = forms.EmailField(label="Staff Email Address", required=True)
    staff_password = forms.CharField(widget=forms.PasswordInput, label="Staff Login Password", required=True)

    class Meta:
        model = ServiceCategory
        fields = ['category_name', 'description', 'is_active']
        labels = {
            'category_name': 'Service Name',
            'description': 'Service Description',
            'is_active': 'Is Active'
        }

    def save(self, commit=True):
        # Save the ServiceCategory first
        service = super().save(commit=commit)
        
        if commit:
            # 1. Assign this service to the selected office
            office = self.cleaned_data['office']
            office.services.add(service)

            # 2. Create the Staff User account
            # We use email as the username to keep it unique and simple
            email = self.cleaned_data['staff_email']
            password = self.cleaned_data['staff_password']
            name = self.cleaned_data['staff_name']
            
            # Check if user with this email already exists to prevent integrity errors
            user, created = User.objects.get_or_create(username=email, defaults={'email': email})
            
            if created:
                user.set_password(password)
                
                # Split first/last name roughly
                name_parts = name.split(' ', 1)
                user.first_name = name_parts[0]
                if len(name_parts) > 1:
                    user.last_name = name_parts[1]
                    
                user.save()
            else:
                # If user already exists, just update their password optionally
                pass
                
            # 3. Map this User to the Office and Service via StaffMember
            StaffMember.objects.get_or_create(
                user=user,
                defaults={
                    'office': office,
                    'service': service,
                    'is_active': True
                }
            )
            
        return service

from .models import Notification

class NotificationCreationForm(forms.ModelForm):
    target_user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        required=False,
        empty_label="All Users (Everyone)",
        help_text="Leave set to 'All Users' to send to everyone in the system."
    )
    
    class Meta:
        model = Notification
        fields = ['notification_type', 'title', 'message', 'target_user']
