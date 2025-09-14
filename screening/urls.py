from django.urls import path
from .views import screen_resumes

urlpatterns = [
    path('screen/', screen_resumes, name='screen_resumes'),
]