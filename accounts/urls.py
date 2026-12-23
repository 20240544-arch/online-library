from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    # Person 2 paths
    path('availability/', views.signup_availability, name='availability'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
]
