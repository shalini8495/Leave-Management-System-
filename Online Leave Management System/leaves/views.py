from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Leave   
from datetime import date
from datetime import date
from django.shortcuts import render
# def home(request):
#     return render(request,'home.html')

# Home Page
def home(request):
    return render(request, 'leaves/home.html')


# Register

def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username is None or password is None:
            return render(request, 'leaves/register.html', {
                'error': 'Form not submitted correctly'
            })

        if username.strip() == "" or password.strip() == "":
            return render(request, 'leaves/register.html', {
                'error': 'All fields are required'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'leaves/register.html', {
                'error': 'Username already exists'
            })

        User.objects.create_user(username=username, password=password)

        return redirect('login')

    return render(request, 'leaves/register.html')

# Login
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'leaves/login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'leaves/login.html')


# Dashboard
@login_required
def dashboard(request):
    leaves = Leave.objects.filter(user=request.user)

    today = date.today()

    for leave in leaves:
        # If not approved/rejected and end date passed
        if leave.status == "Pending" and leave.end_date < today:
            leave.dynamic_status = "Completed"
        else:
            leave.dynamic_status = leave.status

    total_leaves = leaves.count()
    pending = sum(1 for l in leaves if l.dynamic_status == "Pending")
    approved = sum(1 for l in leaves if l.dynamic_status == "Approved")
    rejected = sum(1 for l in leaves if l.dynamic_status == "Rejected")
    completed = sum(1 for l in leaves if l.dynamic_status == "Completed")

    context = {
        'leaves': leaves,
        'total_leaves': total_leaves,
        'pending': pending,
        'approved': approved,
        'rejected': rejected,
        'completed': completed,
    }

    return render(request, 'leaves/dashboard.html', context)
# Apply Leave
@login_required
def apply_leave(request):
    today = date.today()

    if request.method == "POST":
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        reason = request.POST.get('reason')

        # Convert string to date
        start_date_obj = date.fromisoformat(start_date)
        end_date_obj = date.fromisoformat(end_date)

        # ❌ Past date validation
        if start_date_obj < today:
            return render(request, 'leaves/apply_leave.html', {
                'error': 'Start date cannot be in the past',
                'today': today
            })

        # ❌ End date before start date
        if end_date_obj < start_date_obj:
            return render(request, 'leaves/apply_leave.html', {
                'error': 'End date cannot be before start date',
                'today': today
            })

        Leave.objects.create(
            user=request.user,
            start_date=start_date,
            end_date=end_date,
            reason=reason
        )

        return redirect('dashboard')

    return render(request, 'leaves/apply_leave.html', {
        'today': today
    })
# Logout
def logout_view(request):
    logout(request)
    return redirect('login')