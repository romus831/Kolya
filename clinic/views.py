from datetime import datetime

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import AppointmentBookingForm
from .models import Doctor, Service
from .slots import slot_values_for_json


def _slots_bad_request():
    """Единый ответ при невалидных query-параметрах (см. book.html + booking_slots.js)."""
    return JsonResponse({'slots': []}, status=400)


def index(request):
    return render(
        request,
        'clinic/index.html',
        {
            'services_count': Service.objects.filter(is_active=True).count(),
            'doctors_count': Doctor.objects.filter(is_active=True).count(),
        },
    )


def service_list(request):
    services = Service.objects.filter(is_active=True)
    return render(request, 'clinic/service_list.html', {'services': services})


def doctor_list(request):
    doctors = Doctor.objects.filter(is_active=True)
    return render(request, 'clinic/doctor_list.html', {'doctors': doctors})


def book_appointment(request):
    ctx = {'booking_slots_url': reverse('clinic:booking_slots')}
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('clinic:booking_success')
    else:
        form = AppointmentBookingForm()
    ctx['form'] = form
    return render(request, 'clinic/book.html', ctx)


def booking_slots(request):
    # GET ?doctor=&service=&date=YYYY-MM-DD → JSON { "slots": [{ "value", "label" }, ...] } для селекта времени.
    doctor_id = request.GET.get('doctor')
    service_id = request.GET.get('service')
    date_str = request.GET.get('date')
    if doctor_id in (None, '') or service_id in (None, '') or date_str in (None, ''):
        return _slots_bad_request()
    try:
        did = int(doctor_id)
        sid = int(service_id)
        day = datetime.strptime(str(date_str), '%Y-%m-%d').date()
    except ValueError:
        return _slots_bad_request()

    doctor = Doctor.objects.filter(pk=did, is_active=True).first()
    service = Service.objects.filter(pk=sid, is_active=True).first()
    if doctor is None or service is None:
        return _slots_bad_request()

    slots = slot_values_for_json(doctor, service, day)
    return JsonResponse({'slots': slots})


def booking_success(request):
    return render(request, 'clinic/booking_success.html')
