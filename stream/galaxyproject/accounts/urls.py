# accounts/urls.py
from django.urls import path
from . import views


from django.views.generic import TemplateView




urlpatterns = [
    path('', views.home, name='home'),  # index.html
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('login-api/', views.login_view, name='login_api'),
    path('support/', TemplateView.as_view(template_name='accounts/support.html'), name='support'),
    # urls.py
    path('set-display-name/', views.set_display_name, name='set_display_name'),

]



