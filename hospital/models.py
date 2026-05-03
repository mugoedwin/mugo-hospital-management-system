from django.db import models


class Booking(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    department = models.CharField(max_length=100)
    appointment_date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.department} on {self.appointment_date}"


class Appointment(models.Model):
    patient_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    doctor = models.ForeignKey("Doctor", on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.patient_name


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    experience = models.IntegerField(help_text="Years of experience")
    photo = models.ImageField(upload_to="doctors/")
    bio = models.TextField()

    def __str__(self):
        return self.name


class Payment(models.Model):
    patient_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    amount = models.IntegerField()
    transaction_id = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, default="Pending")
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.patient_name
