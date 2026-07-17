from django.urls import path
from . import views

app_name = 'patients'

urlpatterns = [
    path('', views.patient_list, name='patient_list'),
    path('<int:pk>/', views.patient_detail, name='patient_detail'),
    path('profile/edit/', views.my_profile_edit, name='my_profile_edit'),
    path('my-records/', views.my_records, name='my_records'),
]
