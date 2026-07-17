from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    path('book/', views.book_appointment, name='book_appointment'),
    path('', views.appointment_list, name='appointment_list'),
    path('<int:pk>/status/', views.update_status, name='update_status'),
    path('<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
]
