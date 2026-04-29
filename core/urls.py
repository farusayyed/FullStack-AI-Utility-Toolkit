from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from django.http import HttpResponse # <-- Iske bina error aayega
from django.contrib.auth import get_user_model # <-- Iske bina bhi error aayega
from django.conf import settings
from django.conf.urls.static import static

# Tools aur Accounts ke views import karna
from tools.views import text_utility, image_compressor, qr_generator, pdf_merger, bg_remover, scan_magic
from accounts.views import signup_view, dashboard_view
from django.contrib.auth import views as auth_views

# Home Page Function
def home(request):
    return render(request, 'index.html')

# --- SECRET ADMIN SETUP ---
def create_admin_once(request):
    User = get_user_model()
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser("admin", "admin@email.com", "pass1234")
        return HttpResponse("✅ Admin Created! User: admin, Pass: pass1234")
    return HttpResponse("ℹ️ Admin already exists.")

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    
    # Tool Paths
    path('text-tool/', text_utility, name='text_utility'),
    path('image-tool/', image_compressor, name='image_compressor'),
    path('qr-generator/', qr_generator, name='qr_generator'),
    path('pdf-merger/', pdf_merger, name='pdf_merger'),
    path('bg-remover/', bg_remover, name='bg_remover'),
    path('scanner/', scan_magic, name='scan_magic'),

    # Auth Paths
    path('signup/', signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),

    # Secret Link (Bina terminal ke admin banane ke liye)
    path('secret-admin-setup/', create_admin_once),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)