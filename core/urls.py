"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from tools.views import text_utility, image_compressor,qr_generator,pdf_merger,bg_remover,scan_magic
from accounts.views import signup_view, dashboard_view # Signup import karein
from django.contrib.auth import views as auth_views # Login/Logout ke liye
from django.conf import settings
from django.conf.urls.static import static


def home(request):
    return render(request, 'index.html')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('text-tool/', text_utility, name='text_utility'),
    path('image-tool/', image_compressor, name='image_compressor'), 
     path('signup/', signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('qr-generator/', qr_generator, name='qr_generator'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('pdf-merger/', pdf_merger, name='pdf_merger'),
    path('bg-remover/', bg_remover, name='bg_remover'),
    path('scanner/', scan_magic, name='scan_magic'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)