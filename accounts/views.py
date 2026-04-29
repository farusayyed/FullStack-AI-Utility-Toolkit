from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm

from .models import User 
from tools.models import ToolHistory
def signup_view(request):
    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        pass1 = request.POST.get('pass1')
        pass2 = request.POST.get('pass2')


        if pass1 != pass2:
            messages.error(request, "Passwords match nahi ho rahe!")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Ye Username pehle se liya ja chuka hai.")
            return redirect('signup')

     
        myuser = User.objects.create_user(username, email, pass1)
        myuser.save()
        
        messages.success(request, "Account ban gaya! Ab login karein.")
        return redirect('login')

    return render(request, 'accounts/signup.html')
def dashboard_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
        
    
    history = ToolHistory.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'accounts/dashboard.html', {'history': history})