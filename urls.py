from django.urls import path, include
from django.contrib import admin
from django.contrib.auth import views as auth_views
from shared import views as shared_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', shared_views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', shared_views.logout_view, name='logout'),
    path('signup/', shared_views.signup_view, name='signup'),
    path('forgot-password/', shared_views.forgot_password, name='forgot_password'),
    path('feed/', include('mime.urls')),
]
