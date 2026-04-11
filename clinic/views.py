import json
import logging
from datetime import datetime

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .booking_utils import doctor_allowed_for_service
from .forms import AppointmentBookingForm, ConsultationQuickForm, ContactMessageForm
from .models import ContactMessage, Doctor, HeroSlide, Service, ServiceBranch, SiteBranding
from .service_groups import build_service_groups
from .slots import slot_values_for_json

logger = logging.getLogger(__name__)


def _fold(s: str) -> str:
    """Нормализация для поиска без зависимости от LOWER() SQLite по кириллице."""
    return (s or '').casefold()


def _slots_bad_request():
    """Единый ответ при невалидных query-параметрах (см. book.html + booking_slots.js)."""
    return JsonResponse({'slots': []}, status=400)


def index(request):
    hero_slides = list(
        HeroSlide.objects.filter(is_active=True).order_by('sort_order', 'pk')
    )
    branding = SiteBranding.load()
    preview_doctors = list(
        Doctor.objects.filter(is_active=True)
        .prefetch_related('branches')
        .order_by('last_name', 'first_name', 'patronymic')[:8]
    )
    return render(
        request,
        'clinic/index.html',
        {
            'services_count': Service.objects.filter(is_active=True).count(),
            'doctors_count': Doctor.objects.filter(is_active=True).count(),
            'hero_slides': hero_slides,
            'branding': branding,
            'preview_doctors': preview_doctors,
        },
    )


def service_list(request):
    qs = Service.objects.filter(is_active=True).select_related('branch')
    q = (request.GET.get('q') or '').strip()

    branch_raw = (request.GET.get('branch') or '').strip()
    filter_branch = ''
    if branch_raw:
        try:
            bid = int(branch_raw)
        except (TypeError, ValueError):
            bid = None
        if bid is not None and ServiceBranch.objects.filter(pk=bid, is_active=True).exists():
            filter_branch = str(bid)
            qs = qs.filter(branch_id=bid)

    rows = list(qs.order_by('name'))
    if q:
        qf = _fold(q)
        rows = [s for s in rows if qf in _fold(s.name) or qf in _fold(s.description)]

    branches = ServiceBranch.objects.filter(is_active=True).order_by('sort_order', 'name')
    if filter_branch:
        b = ServiceBranch.objects.filter(pk=int(filter_branch), is_active=True).first()
        service_groups = build_service_groups(rows, branches, filter_branch=b)
    else:
        service_groups = build_service_groups(rows, branches)

    return render(
        request,
        'clinic/service_list.html',
        {
            'service_groups': service_groups,
            'filter_q': q,
            'filter_branch': filter_branch,
            'branches': branches,
        },
    )


def doctor_list(request):
    doctors = Doctor.objects.filter(is_active=True)
    q = (request.GET.get('q') or '').strip()
    branch_raw = (request.GET.get('branch') or '').strip()
    filter_branch = ''
    if branch_raw:
        try:
            bid = int(branch_raw)
        except (TypeError, ValueError):
            bid = None
        if bid is not None and ServiceBranch.objects.filter(pk=bid, is_active=True).exists():
            filter_branch = str(bid)
            doctors = doctors.filter(branches__pk=bid).distinct()

    if q:
        qf = _fold(q)
        doctors = sorted(
            (
                d
                for d in doctors
                if qf in _fold(d.first_name)
                or qf in _fold(d.last_name)
                or qf in _fold(d.patronymic)
                or qf in _fold(d.specialization)
            ),
            key=lambda d: (
                d.last_name or '',
                d.first_name or '',
                d.patronymic or '',
            ),
        )
    else:
        doctors = doctors.order_by('last_name', 'first_name', 'patronymic')

    branches = ServiceBranch.objects.filter(is_active=True).order_by('sort_order', 'name')
    return render(
        request,
        'clinic/doctor_list.html',
        {
            'doctors': doctors,
            'filter_q': q,
            'filter_branch': filter_branch,
            'branches': branches,
        },
    )


def doctor_detail_redirect_from_pk(request, pk: int):
    doctor = get_object_or_404(
        Doctor.objects.filter(is_active=True).only('slug'),
        pk=pk,
    )
    return redirect('clinic:doctor_detail', slug=doctor.slug, permanent=True)


def doctor_detail(request, slug: str):
    doctor = get_object_or_404(
        Doctor.objects.filter(is_active=True).prefetch_related('branches'),
        slug=slug,
    )
    return render(
        request,
        'clinic/doctor_detail.html',
        {
            'doctor': doctor,
        },
    )


def book_appointment(request):
    ctx = {
        'booking_slots_url': reverse('clinic:booking_slots'),
        'booking_doctors_url': reverse('clinic:booking_doctors'),
    }
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('clinic:booking_success')
    else:
        initial = {}
        raw_sid = request.GET.get('service')
        if raw_sid not in (None, ''):
            try:
                sid = int(raw_sid)
            except (TypeError, ValueError):
                sid = None
            if sid is not None and Service.objects.filter(pk=sid, is_active=True).exists():
                initial['service'] = sid
        raw_did = request.GET.get('doctor')
        if raw_did not in (None, ''):
            try:
                did = int(raw_did)
            except (TypeError, ValueError):
                did = None
            if did is not None and Doctor.objects.filter(pk=did, is_active=True).exists():
                initial['doctor'] = did
        form = AppointmentBookingForm(initial=initial)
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
    if not doctor_allowed_for_service(doctor, service):
        return JsonResponse({'slots': []}, status=400)

    slots = slot_values_for_json(doctor, service, day)
    return JsonResponse({'slots': slots})


def booking_doctors(request):
    """GET ?service=<id> → врачи для услуги по веткам; без service — все активные врачи."""
    from .booking_utils import doctors_for_service

    raw = request.GET.get('service')
    if raw in (None, ''):
        qs = Doctor.objects.filter(is_active=True).order_by(
            'last_name',
            'first_name',
            'patronymic',
        )
        doctors = [{'id': d.pk, 'label': str(d)} for d in qs]
        return JsonResponse({'doctors': doctors})
    try:
        sid = int(raw)
    except (TypeError, ValueError):
        return JsonResponse({'doctors': []}, status=400)
    service = Service.objects.filter(pk=sid, is_active=True).first()
    if service is None:
        return JsonResponse({'doctors': []}, status=400)
    qs = doctors_for_service(service)
    doctors = [{'id': d.pk, 'label': str(d)} for d in qs]
    return JsonResponse({'doctors': doctors})


def booking_success(request):
    return render(request, 'clinic/booking_success.html')


@require_POST
def consultation_quick(request):
    """JSON (или form POST): заявка из боковой панели «Консультация» → ContactMessage."""
    ct = (request.content_type or '').lower()
    if 'application/json' in ct:
        try:
            payload = json.loads(request.body.decode())
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse(
                {'ok': False, 'errors': {'__all__': ['Некорректный запрос']}},
                status=400,
            )
        if not isinstance(payload, dict):
            return JsonResponse(
                {'ok': False, 'errors': {'__all__': ['Некорректный запрос']}},
                status=400,
            )
    else:
        payload = request.POST

    form = ConsultationQuickForm(data=payload)
    if form.is_valid():
        obj = ContactMessage.objects.create(
            name=form.cleaned_data['name'],
            phone=form.cleaned_data['phone'],
            email='',
            message='Заявка на консультацию (боковая форма)',
        )
        subject = f'Консультация с сайта: {obj.name}'
        body = f'Имя: {obj.name}\nТелефон: {obj.phone}\n\n{obj.message}'
        try:
            send_mail(
                subject,
                body,
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_TO_EMAIL],
                fail_silently=False,
            )
        except Exception:
            logger.exception('Не удалось отправить письмо по консультации id=%s', obj.pk)
        return JsonResponse({'ok': True})

    errors = {k: [str(x) for x in v] for k, v in form.errors.items()}
    return JsonResponse({'ok': False, 'errors': errors}, status=400)


def privacy_policy(request):
    """Статическая страница для ссылки из форм и боковой панели (ПДн)."""
    return render(request, 'clinic/privacy.html')


def contact(request):
    if request.method == 'POST':
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            obj = form.save()
            subject = f'Обращение с сайта: {obj.name}'
            body = (
                f'Имя: {obj.name}\n'
                f'Телефон: {obj.phone}\n'
                f'Email: {obj.email or "—"}\n\n'
                f'{obj.message}'
            )
            try:
                send_mail(
                    subject,
                    body,
                    settings.DEFAULT_FROM_EMAIL,
                    [settings.CONTACT_TO_EMAIL],
                    fail_silently=False,
                )
            except Exception:
                logger.exception('Не удалось отправить письмо по обращению id=%s', obj.pk)
            messages.success(
                request,
                'Спасибо! Сообщение принято. Мы свяжемся с вами в ближайшее время.',
            )
            return redirect('clinic:contact')
    else:
        form = ContactMessageForm()
    return render(
        request,
        'clinic/contact.html',
        {
            'form': form,
            'clinic_phone': settings.CLINIC_CONTACT_PHONE,
            'clinic_address': settings.CLINIC_CONTACT_ADDRESS,
        },
    )
