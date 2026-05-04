from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static

from django.contrib.auth import views as auth_views

from tools.views import (
    text_utility,
    image_compressor,
    qr_generator,
    pdf_merger,
    scan_magic,
    age_calculator,
    image_to_pdf,
    signature_creator,
    focus_studio,
    text_to_handwriting,
    blog_list,
    blog_detail,translate_tool
)

from accounts import views as account_views


# 🏠 Home Page
def home(request):
    return render(request, 'index.html')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),

    # ---------------- TOOLS ----------------
    path('text-tool/', text_utility, name='text_utility'),
    path('image-tool/', image_compressor, name='image_compressor'),
    path('qr-generator/', qr_generator, name='qr_generator'),
    path('pdf-merger/', pdf_merger, name='pdf_merger'),
    path('scanner/', scan_magic, name='scan_magic'),
    path('age-calculator/', age_calculator, name='age_calculator'),
    path('image-to-pdf/', image_to_pdf, name='img_to_pdf'),
    path('signature-creator/', signature_creator, name='signature_creator'),
    path('focus-studio/', focus_studio, name='focus_studio'),
    path('assignment-ai/', text_to_handwriting, name='handwriting_tool'),

    # ---------------- AUTH ----------------
    path('signup/', account_views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('dashboard/', account_views.dashboard_view, name='dashboard'),

    # ---------------- BLOG ----------------
    path('blog/', blog_list, name='blog_list'),
    path('blog/<slug:slug>/', blog_detail, name='blog_detail'),
    path('translator/', translate_tool, name='translator_tool'),
]

# MEDIA FILES (development only)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)