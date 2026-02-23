from django.urls import path
from . import views


urlpatterns = [
    path('resume_matcher/', views.resume_matcher, name='resume_matcher'),
]
