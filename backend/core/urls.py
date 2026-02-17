from django.urls import path
from .views import CreateUserView, LoginView, LogoutView

app_name = 'core'

urlpatterns = [
    path('register/', CreateUserView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
