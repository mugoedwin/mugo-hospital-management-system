from django import forms
from .models import Appointment, Doctor


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea)


class BookingForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    department = forms.ChoiceField(choices=[
        ('cardiology', 'Cardiology'),
        ('pediatrics', 'Pediatrics'),
        ('orthopedics', 'Orthopedics'),
        # Add more options if needed
    ])
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"})
    )
    notes = forms.CharField(widget=forms.Textarea, required=False)


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = "__all__"


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = "__all__"
        widgets = {
            "patient_name": forms.TextInput(attrs={"placeholder": "Your Name"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone Number"}),
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time"}),
            "status": forms.HiddenInput(),
        }
