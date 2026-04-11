from django.urls import path

from . import views

app_name = 'clinic'

urlpatterns = [
    path('', views.index, name='index'),
    path('services/', views.service_list, name='service_list'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/<int:pk>/', views.doctor_detail_redirect_from_pk, name='doctor_detail_legacy'),
    # str: кириллица в slug (конвертер <slug:slug> — только ASCII).
    path('doctors/<str:slug>/', views.doctor_detail, name='doctor_detail'),
    path('book/', views.book_appointment, name='book'),
    path('book/slots/', views.booking_slots, name='booking_slots'),
    path('book/doctors/', views.booking_doctors, name='booking_doctors'),
    path('book/success/', views.booking_success, name='booking_success'),
    path('contact/', views.contact, name='contact'),
    path('consultation/quick/', views.consultation_quick, name='consultation_quick'),
    path('privacy/', views.privacy_policy, name='privacy'),
]
