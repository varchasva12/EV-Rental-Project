from email.mime import message

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, redirect
from urllib3 import request
from .models import Notification, Scooter, User, Ride
from django.utils import timezone

from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render
import random
def test_email(request):
    send_mail(
        "Test Email from EV Rental",
        "If you received this email,Django email setup is working.",
        settings.EMAIL_HOST_USER,
        ["evrentalotp@gmail.com"],
        fail_silently=False
    )
    return HttpResponse("Email sent successfully!")

from django.contrib.auth.models import User

from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render
import random
from django.utils import timezone

import random
from django.shortcuts import render
from django.contrib.auth.models import User
from django.utils import timezone

def send_otp(request):

    if request.method == "POST":

        email = request.POST.get("email")
        if not User.objects.filter(email=email).exists():
            return render(request, "login.html", {
                "error": "Email not registered"
            })
        otp = random.randint(100000, 999999)

        request.session["otp"] = str(otp)
        request.session["email"] = email
        request.session["otp_time"] = str(timezone.now())

        send_mail(
            "Your EV Rental OTP",
            f"Your OTP is {otp}",
            settings.EMAIL_HOST_USER,
            [email],
            fail_silently=False,
        )

        print("======== OTP ========")
        print("OTP:", otp)
        print("=====================")

        return render(request, "login.html", {
            "message": "OTP generated (check terminal)",
            "email": email
        })

    return render(request, "login.html")
from datetime import timedelta
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import redirect, HttpResponse
from django.contrib.auth.models import User

def verify_otp(request):

    if request.method == "POST":

        user_otp = request.POST.get("otp")
        session_otp = request.session.get("otp")
        otp_time = request.session.get("otp_time")
        email = request.session.get("email")
        if not email:
            return redirect("/login/")
        if otp_time:
            otp_time = timezone.datetime.fromisoformat(otp_time)
            if timezone.now() - otp_time > timedelta(minutes=5):
                messages.error(request, "OTP expired")
                return HttpResponse("OTP expired")
        if str(user_otp) == str(session_otp):
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, "User not found. Please sign up.")
                return redirect("/signup/")
            request.session["user_id"] = user.id
            request.session.pop("otp", None)
            request.session.pop("otp_time", None)
            # QR flow handling
            next_scooter = request.session.get("next_scooter")
            if next_scooter:
                request.session.pop("next_scooter", None)
                return redirect(f"/start-scooter/{next_scooter}/")
            return redirect("/dashboard/")

        else:
            messages.error(request, "Invalid OTP")
            return HttpResponse("Invalid OTP")

    return redirect("/login/")
def index(request):
    return render(request, 'index.html')
def login_page(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        try:
            user = User.objects.get(email=email)
            if user.password == password:
                request.session["user_id"] = user.id
                request.session["username"] = user.name
                return redirect("/dashboard/")
            else:
                return render(request, "login.html", {"error": "Wrong password"})
        except User.DoesNotExist:
            return render(request, "login.html", {"error": "User not found"})
    return render(request, "login.html")
def signup(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        college = request.POST.get("college")
        hostel = request.POST.get("hostel")
        password = request.POST.get("password")
        if User.objects.filter(email=email).exists():
            return render(request, "signup.html", {"error": "User already exists"})
        user = User(
            name=name,
            email=email,
            college=college,
            hostel=hostel,
            password=password
        )
        user.save()
        return redirect("/login/")
    return render(request, 'signup.html')
from django.db.models import Avg, Sum
def dashboard(request):
    user_id = request.session.get("user_id")

    print("DASHBOARD SESSION:", user_id)

    if user_id is None:
        return redirect("/login/")

    user = User.objects.get(id=user_id)

    total_distance = 0
    total_fare = 0

    rides = Ride.objects.filter(user=user)

    for ride in rides:
        total_distance += ride.distance
        total_fare += ride.fare

    available_scooters = Scooter.objects.filter(
        status="Available"
    ).count()

    booked_scooters = Scooter.objects.filter(
        reserved=True
    ).count()

    low_battery_scooters = Scooter.objects.filter(
        battery__lt=20
    ).count()

    maintenance_scooters = Scooter.objects.filter(
        battery__lt=10
    ).count()
    completed_rides = Ride.objects.filter(
    user=user,
    status="Completed"
    ).count()

    active_rides = Ride.objects.filter(
       user=user,
       status="Booked"
        ).count()

    avg_rating = Ride.objects.filter(
        user=user,
        rating__isnull=False
    ).aggregate(Avg("rating"))["rating__avg"] or 0
    notifications = Notification.objects.filter(
    user=user
    ).order_by('-created_at')[:5]
    return render(
        request,
        "dashboard.html",
        {
            "user": user,
            "rides": rides,
            "total_distance": total_distance,
            "total_fare": total_fare,
            "available_scooters": available_scooters,
            "booked_scooters": booked_scooters,
            "low_battery_scooters": low_battery_scooters,
            "maintenance_scooters": maintenance_scooters,
            "completed_rides": completed_rides,
            "active_rides": active_rides,
            "avg_rating": avg_rating,
            "notifications": notifications,
        }
    )
from django.utils import timezone

def start_ride(request, ride_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    user = User.objects.get(id=user_id)

    ride = Ride.objects.get(id=ride_id)

    ride.start_time = timezone.now()
    ride.status = "In-Ride"
    ride.save()

    Notification.objects.create(
        user=user,
        message=f"🚀 Ride started on Scooter {ride.scooter.scooter_number}"
    )

    return redirect(f"/ride/{ride.id}/")
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import Ride
from .models import Notification

from django.shortcuts import redirect
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

def end_ride(request, ride_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    user = User.objects.get(id=user_id)

    ride = Ride.objects.get(
        id=ride_id,
        user=user
    )

    # End Time
    ride.end_time = timezone.now()

    # Duration in minutes
    duration = (
        ride.end_time - ride.start_time
    ).total_seconds() / 60

    # Distance estimation
    ride.distance = round(duration * 0.5, 2)

    # Fare Calculation
    rate = 5
    ride.fare = round(duration * rate, 2)

    ride.status = "Completed"
    ride.save()

    # Scooter Update
    scooter = ride.scooter

    battery_used = int(duration / 2)

    scooter.battery -= battery_used

    if scooter.battery < 0:
        scooter.battery = 0

    scooter.status = "Available"
    scooter.reserved = False
    scooter.reserved_by = None
    scooter.reservation_time = None

    scooter.save()

    # Notification
    Notification.objects.create(
        user=user,
        message=f"✅ Ride completed • Fare ₹{ride.fare} • Battery {scooter.battery}%"
    )

    # Email
    send_mail(
        "Ride Completed ✅",
        f"""
Hello,

Your ride has been completed successfully.

Scooter: {scooter.scooter_number}

Distance: {ride.distance} km

Fare: ₹{ride.fare}

Remaining Battery: {scooter.battery}%

Thank you for using EV Rental.

EV Rental Team
""",
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False
    )

    return redirect(f"/payment/{ride.id}/")
from django.db.models import Sum, Avg

def profile(request):

    user_id = request.session.get("user_id")

    if user_id is None:
        return redirect("/login/")

    user = User.objects.get(id=user_id)

    if request.method == "POST":
        user.name = request.POST.get("name")
        user.college = request.POST.get("college")
        user.hostel = request.POST.get("hostel")
        user.save()
        return redirect("/profile/")

    rides = Ride.objects.filter(user=user)

    total_rides = rides.count()

    total_distance = rides.aggregate(
        Sum("distance")
    )["distance__sum"] or 0

    total_fare = rides.aggregate(
        Sum("fare")
    )["fare__sum"] or 0

    avg_rating = rides.filter(
        rating__isnull=False
    ).aggregate(
        Avg("rating")
    )["rating__avg"]

    return render(
        request,
        "profile.html",
        {
            "user": user,
            "total_rides": total_rides,
            "total_distance": round(total_distance, 2),
            "total_fare": round(total_fare, 2),
            "avg_rating": round(avg_rating, 1) if avg_rating else 0
        }
    )
def myrides(request):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    user = User.objects.get(id=user_id)

    rides = Ride.objects.filter(
        user=user
    ).order_by("-id")

    total_distance = rides.aggregate(
        Sum("distance")
    )["distance__sum"] or 0

    total_fare = rides.aggregate(
        Sum("fare")
    )["fare__sum"] or 0

    completed_rides = rides.filter(
        status="Completed"
    ).count()

    return render(
        request,
        "myrides.html",
        {
            "rides": rides,
            "total_distance": round(total_distance, 2),
            "total_fare": round(total_fare, 2),
            "completed_rides": completed_rides
        }
    )

def ride_page(request,ride_id):
    if not request.session.get("user_id"):
        return redirect("/login/")
    ride=Ride.objects.get(id=ride_id)
    now=timezone.now()
    if ride.start_time:
        duration=(now-ride.start_time).total_seconds()
    else:
        duration=0
    return render(request,"ride.html",{"ride":ride, "duration": int(duration)})


from django.shortcuts import render, get_object_or_404, redirect

def ride_summary(request, ride_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    ride = get_object_or_404(
        Ride,
        id=ride_id,
        user_id=user_id
    )

    duration = 0

    if ride.start_time and ride.end_time:
        duration = round(
            (ride.end_time - ride.start_time).total_seconds() / 60,
            2
        )

    context = {
        "ride": ride,
        "duration": duration
    }

    return render(
        request,
        "ride_summary.html",
        context
    )
from .models import User, Ride, Scooter
from django.shortcuts import render, redirect
def book(request):
    if not request.session.get("user_id"):
        return redirect("/login/")

    user = User.objects.get(id=request.session["user_id"])

    if request.method == "POST":

        scooter = Scooter.objects.filter(status="Available").first()

        if not scooter:
            return render(request, "book.html", {"error": "No scooters available"})

        ride = Ride.objects.create(
            user=user,
            scooter=scooter,
            distance=0,
            fare=0,
            status="Booked"
        )

        scooter.status = "Booked"
        scooter.save()
        Notification.objects.create(
    user=user,
    message="🛵 Scooter booked successfully"
)
        return redirect(f"/start_ride/{ride.id}/")

    return render(request, "book.html")

def about(request):
    return render(request, 'about.html')
def logout_view(request):
    request.session.flush()
    return redirect("/login/")

def scooters(request):
    if not request.session.get("user_id"):
        return redirect("/login/")
    scooters=Scooter.objects.filter(status="Available")

    return render(request,"scooters.html",{"scooters":scooters})

from django.shortcuts import redirect
from django.http import HttpResponse
from .models import Scooter, Ride, User
from django.utils import timezone

def scooter_map(request):
    if not request.session.get("user_id"):
        return redirect("/login/")
    scooters=Scooter.objects.all()
    available_count = Scooter.objects.filter(reserved=False).count()
    reserved_count = Scooter.objects.filter(reserved=True).count()
    return render(request,"scooter_map.html",{"scooters":scooters, "available_count":available_count, "reserved_count":reserved_count})
from django.shortcuts import redirect
from django.http import HttpResponse
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

def start_scooter(request, scooter_id):

    # Login check
    if not request.session.get("user_id"):
        request.session["next_scooter"] = scooter_id
        return redirect("/login/")

    user = User.objects.get(id=request.session["user_id"])
    scooter = Scooter.objects.get(id=scooter_id)

    # Already in ride
    if scooter.status == "In Ride":
        return HttpResponse("Scooter already in use")

    # Battery restriction
    if scooter.battery < 40:
        return HttpResponse("Battery too low. Choose another scooter.")

    # Create ride
    ride = Ride.objects.create(
        user=user,
        scooter=scooter,
        start_time=timezone.now(),
        status="In Ride",
        distance=0,
        fare=0
    )

    # Update scooter
    scooter.status = "In Ride"
    scooter.reserved = False
    scooter.reserved_by = None
    scooter.reservation_time = None
    scooter.save()

    # Notification
    Notification.objects.create(
        user=user,
        message=f"🚀 Ride started on {scooter.scooter_number}"
    )

    # Email
    send_mail(
        "Ride Started 🚀",
        f"""
Hello,

Your ride has started successfully.

Scooter: {scooter.scooter_number}

Enjoy your ride!

EV Rental Team
""",
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False
    )

    return redirect(f"/ride/{ride.id}/")
import razorpay
from django.conf import settings

def payment_page(request, ride_id):

    ride = Ride.objects.get(id=ride_id)

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    amount = max(int(ride.fare * 100), 100)

    payment = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": "1"
    })

    return render(
        request,
        "payment.html",
        {
            "ride": ride,
            "payment": payment,
            "razorpay_key": settings.RAZORPAY_KEY_ID
        }
    )
import json
import razorpay
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

@csrf_exempt
@csrf_exempt
def verify_payment(request):

    if request.method == "POST":

        data = json.loads(request.body)

        ride = Ride.objects.get(
            id=data["ride_id"]
        )

        client = razorpay.Client(
            auth=(
                settings.RAZORPAY_KEY_ID,
                settings.RAZORPAY_KEY_SECRET
            )
        )

        params_dict = {
            'razorpay_order_id': data['razorpay_order_id'],
            'razorpay_payment_id': data['razorpay_payment_id'],
            'razorpay_signature': data['razorpay_signature']
        }

        try:

            client.utility.verify_payment_signature(
                params_dict
            )

            send_mail(
                "Payment Successful 💳",
                f"""
Hello,

Your payment has been received successfully.

Ride ID: {ride.id}
Amount: ₹{ride.fare}

Thank you for using EV Rental.

EV Rental Team
                """,
                settings.EMAIL_HOST_USER,
                [ride.user.email],
                fail_silently=False
            )

            Notification.objects.create(
                user=ride.user,
                message="Payment successful"
            )

            return JsonResponse(
                {"status": "success"}
            )

        except:

            return JsonResponse(
                {"status": "failed"}
            )
from django.shortcuts import render, redirect, get_object_or_404

def review_ride(request, ride_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    ride = get_object_or_404(
        Ride,
        id=ride_id,
        user_id=user_id
    )

    if request.method == "POST":

        ride.rating = int(
            request.POST.get("rating")
        )

        ride.review = request.POST.get(
            "review"
        )

        ride.save()

        Notification.objects.create(
            user=ride.user,
            message="⭐ Thanks for rating your ride!"
        )

        return redirect("/dashboard/")

    return render(
        request,
        "review_ride.html",
        {
            "ride": ride
        }
    )

from django.db.models import Avg

def admin_reviews(request):

    rides = Ride.objects.exclude(
        rating__isnull=True
    )

    total_reviews = rides.count()

    avg_rating = rides.aggregate(
        Avg("rating")
    )["rating__avg"]

    if avg_rating:
        avg_rating = round(avg_rating, 1)
    else:
        avg_rating = 0

    positive_reviews = rides.filter(
        rating__gte=4
    ).count()

    positive_percentage = 0

    if total_reviews > 0:
        positive_percentage = round(
            (positive_reviews / total_reviews) * 100
        )

    return render(
        request,
        "admin_reviews.html",
        {
            "rides": rides,
            "total_reviews": total_reviews,
            "avg_rating": avg_rating,
            "positive_percentage": positive_percentage
        }
    )
# *Admin dashboard
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from .models import Ride, Scooter,User
from .models import SOSAlert
from .models import Notification
def admin_dashboard(request):
    print("Admin Dashboard opened")
    total_users = User.objects.count()
    total_scooters = Scooter.objects.count()
    total_rides = Ride.objects.count()
    sos_count = SOSAlert.objects.count()
    active_rides = Ride.objects.filter(status="Active").count()
    completed_rides = Ride.objects.filter(status="Completed").count()

    total_revenue = sum(
        ride.fare for ride in Ride.objects.filter(status="Completed")
    )
    scooters=Scooter.objects.all()
    recent_rides=Ride.objects.order_by("-id")[:10]

    context = {
        "total_users": total_users,
        "total_scooters": total_scooters,
        "total_rides": total_rides,
        "active_rides": active_rides,
        "completed_rides": completed_rides,
        "total_revenue": total_revenue,
        "notifications": Notification.objects.order_by("-created_at")[:5],
    }
    context["scooters"] = scooters
    context["recent_rides"] = recent_rides
    return render(request, "admin_dashboard.html", context)

def admin_vehicles(request):
    scooters=Scooter.objects.all()
    return render(request,"admin_vehicles.html",{"scooters":scooters})

def admin_users(request):
    users=User.objects.all()
    return render(request,"admin_users.html",{"users":users});

def admin_rides(request):
    rides=Ride.objects.all().order_by("-id")
    return render(request,"admin_rides.html",{"rides":rides});

def admin_payments(request):
    rides=Ride.objects.filter(payment_status="Paid")
    return render(request,"admin_payments.html",{"rides":rides});
def is_admin(request):
    return request.session.get("user_email")=="admin@evrental.com"

def add_scooter(request):

    if request.method == "POST":

        Scooter.objects.create(
            scooter_number=request.POST["scooter_number"],
            battery=request.POST["battery"],
            status=request.POST["status"],
            latitude=request.POST["latitude"],
            longitude=request.POST["longitude"]
        )

        return redirect("admin_vehicles")

    return render(request, "add_scooter.html")
def admin_users(request):

    users = User.objects.all()

    return render(
        request,
        "admin_users.html",
        {
            "users": users
        }
    )

def admin_rides(request):

    rides = Ride.objects.all().order_by("-id")

    return render(
        request,
        "admin_rides.html",
        {
            "rides": rides
        }
    )
def admin_payments(request):

    rides = Ride.objects.filter(fare__gt=0).order_by("-id")

    total_revenue = sum(
        ride.fare for ride in rides
    )

    return render(
        request,
        "admin_payments.html",
        {
            "rides": rides,
            "total_revenue": round(total_revenue,2)
        }
    )
import json
def admin_map(request):

    scooters = Scooter.objects.all()

    scooters_data = []

    for scooter in scooters:

        scooters_data.append({
            "number": scooter.scooter_number,
            "battery": scooter.battery,
            "status": scooter.status,
            "lat": scooter.latitude,
            "lng": scooter.longitude,
            "reserved": scooter.reserved,
            "user": scooter.reserved_by.email if scooter.reserved_by else "None"
        })

    return render(
        request,
        "admin_map.html",
        {
            "scooters_json": json.dumps(scooters_data)
        }
    )
def admin_analytics(request):

    total_users = User.objects.count()
    total_scooters = Scooter.objects.count()
    total_rides = Ride.objects.count()

    total_revenue = sum(
        ride.fare for ride in Ride.objects.all()
    )

    return render(
        request,
        "admin_analytics.html",
        {
            "total_users": total_users,
            "total_scooters": total_scooters,
            "total_rides": total_rides,
            "total_revenue": round(total_revenue, 2),
        }
    )
from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone

def reserve_scooter(request, scooter_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    user = User.objects.get(id=user_id)
    scooter = Scooter.objects.get(id=scooter_id)

    # Already Reserved
    if scooter.reserved:
        messages.error(
            request,
            "This scooter is already reserved."
        )
        return redirect("/scooters/")

    # Low Battery Check
    if scooter.battery < 20:
        messages.error(
            request,
            "Scooter battery is too low for booking."
        )
        return redirect("/scooters/")

    scooter.reserved = True
    scooter.reserved_by = user
    scooter.reservation_time = timezone.now()

    scooter.save()

    messages.success(
        request,
        "Scooter reserved successfully!"
    )
    Notification.objects.create(
    user=user,
    message=f"🛵 Scooter {scooter.scooter_number} reserved successfully"
    )
    return redirect(f"/start-scooter/{scooter.id}/")
def notifications(request):

    user_id = request.session.get("user_id")

    user = User.objects.get(id=user_id)

    notifications = Notification.objects.filter(
        user=user
    ).order_by("-created_at")

    return render(
        request,
        "notifications.html",
        {
            "notifications": notifications
        }
    )

from .models import SOSAlert

def sos_alert(request, scooter_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("/login/")

    user = User.objects.get(id=user_id)
    scooter = Scooter.objects.get(id=scooter_id)

    SOSAlert.objects.create(
        user=user,
        scooter=scooter,
        latitude=scooter.latitude,
        longitude=scooter.longitude
    )
    send_mail(
    "🚨 SOS ALERT",
    f"""
Emergency SOS Triggered

Scooter ID: {scooter_id}

Immediate attention required.
""",
    settings.EMAIL_HOST_USER,
    ["evrentalotp@gmail.com"],
    fail_silently=False
)
    Notification.objects.create(
    user=user,
    message="🚨 SOS Alert sent successfully"
)
    return render(request, "sos_success.html")

from .models import SOSAlert

def admin_sos_alerts(request):

    alerts = SOSAlert.objects.all().order_by("-created_at")

    return render(
        request,
        "admin_sos_alerts.html",
        {
            "alerts": alerts
        }
    )
import qrcode
from django.http import HttpResponse
def generate_qr(request, scooter_id):

    scooter = Scooter.objects.get(id=scooter_id)

    qr = qrcode.make(
        f"http://127.0.0.1:8000/scooter/{scooter.id}/"
    )

    response = HttpResponse(content_type="image/png")

    qr.save(response, "PNG")

    return response

def scooter_detail(request, scooter_id):

    scooter = Scooter.objects.get(id=scooter_id)

    return render(
        request,
        "scooter_detail.html",
        {
            "scooter": scooter
        }
    )
def scan_qr(request):
    if not request.session.get("user_id"):
        return redirect("/login/")

    return render(request, "scan_qr.html")