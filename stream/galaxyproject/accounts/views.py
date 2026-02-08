from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from .models import CustomUser
import json


# 👇 Homepage/Index Page — sabke liye accessible
def home(request):
    return render(request, 'accounts/index.html')


# 👇 Login Page View
def login_page(request):
    return render(request, 'accounts/login.html')


# 👇 Signup (API)
@csrf_exempt
def signup_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        name = data.get('name')
        dob = data.get('dob')
        email = data.get('email')
        password = data.get('password')
        phone = data.get('phone')
        country_code = data.get('countryCode')

        user = CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name,
            dob=dob,
            phone=phone
        )

        login(request, user)

        return JsonResponse({'success': True})


# 👇 Login (API)
@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')

        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            return JsonResponse({'success': True, 'name': user.display_name})
        return JsonResponse({'success': False})


# 👇 Logout View
def logout_view(request):
    logout(request)
    return redirect('/')  # redirect to home page (index.html)

    # views.py
@csrf_exempt
def set_display_name(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        display_name = data.get('display_name')

        if CustomUser.objects.filter(display_name=display_name).exists():
            return JsonResponse({'success': False, 'error': 'Display name already taken'})

        user = request.user
        if user.is_authenticated:
            user.display_name = display_name
            user.save()
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False, 'error': 'User not authenticated'})

