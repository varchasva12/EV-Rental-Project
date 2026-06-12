from django.db import models
                
# Create your models here.
class User(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField(unique=True)
    college=models.CharField(max_length=100)
    hostel=models.CharField(max_length=100)
    password=models.CharField(max_length=100)

    def __str__(self):
        return self.email
 
class Scooter(models.Model):
    scooter_number = models.CharField(max_length=20, unique=True)

    # Battery Percentage
    battery = models.IntegerField(default=100)

    status = models.CharField(max_length=20, default="Available")

    latitude = models.FloatField()
    longitude = models.FloatField()

    reserved = models.BooleanField(default=False)

    reserved_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    reservation_time = models.DateTimeField(null=True, blank=True)

    # Battery Health Indicator
    def battery_status(self):
        if self.battery >= 70:
            return "Good"
        elif self.battery >= 30:
            return "Moderate"
        return "Low"

    # Maintenance Check
    def needs_maintenance(self):
        return self.battery < 10

    # Booking Restriction
    def can_be_booked(self):
        return self.battery >= 20 and not self.reserved

    def __str__(self):
        return f"{self.scooter_number} ({self.battery}%)"
    
class Ride(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    scooter=models.ForeignKey(Scooter,on_delete=models.CASCADE)
    distance = models.FloatField(default=0)
    fare = models.FloatField(default=0)
    status = models.CharField(max_length=20, default="Booked")
    date=models.DateTimeField(auto_now_add=True)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)

    rating=models.IntegerField(null=True, blank=True)
    review=models.TextField(null=True, blank=True)
    def __str__(self):
        return f"{self.user.email} -{self.fare}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    

    def __str__(self):
        return self.message
    
class SOSAlert(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    scooter=models.ForeignKey(Scooter,on_delete=models.CASCADE)
    latitude = models.FloatField()
    longitude = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"SOS by {self.user.name}"
    
