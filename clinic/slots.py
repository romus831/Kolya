"""Расчёт свободных слотов для записи на приём (врач + услуга + дата)."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta

from django.utils import timezone

from .models import Appointment, Doctor, Service

WORK_START_HOUR = 9
WORK_END_HOUR = 18
MIN_STEP_MINUTES = 15
BOOKING_HORIZON_DAYS = 30
BUFFER_MINUTES = 15


def next_bookable_date(reference: date | None = None) -> date:
    """
    Ближайший день, на который по правилам клиники можно записаться:
    будний день, не раньше сегодня и не дальше горизонта.
    """
    today = timezone.localdate()
    last = today + timedelta(days=BOOKING_HORIZON_DAYS)
    d = reference if reference is not None else today
    if d < today:
        d = today
    for _ in range(14):
        if d > last:
            return today
        if d.weekday() < 5:
            return d
        d += timedelta(days=1)
    return today


def slot_step_minutes(service: Service) -> int:
    return max(MIN_STEP_MINUTES, min(30, int(service.duration_minutes)))


def _combine_local(d: date, t: time) -> datetime:
    tz = timezone.get_current_timezone()
    return timezone.make_aware(datetime.combine(d, t), tz)


def busy_intervals_for_doctor(doctor: Doctor, day: date) -> list[tuple[datetime, datetime]]:
    day_start = _combine_local(day, time.min)
    day_end = day_start + timedelta(days=1)
    qs = (
        Appointment.objects.filter(
            doctor=doctor,
            starts_at__gte=day_start,
            starts_at__lt=day_end,
        )
        .exclude(status=Appointment.Status.CANCELLED)
        .select_related('service')
    )
    out: list[tuple[datetime, datetime]] = []
    for a in qs:
        dur = int(a.service.duration_minutes)
        end = a.starts_at + timedelta(minutes=dur)
        out.append((a.starts_at, end))
    return out


def intervals_overlap(
    s1: datetime,
    e1: datetime,
    s2: datetime,
    e2: datetime,
) -> bool:
    return s1 < e2 and s2 < e1


def available_slots(
    doctor: Doctor,
    service: Service,
    day: date,
) -> list[tuple[datetime, str]]:
    """
    Список (aware datetime начала слота, подпись «ЧЧ:ММ») в локальной таймзоне.
    """
    if day.weekday() >= 5:
        return []

    today = timezone.localdate()
    if day < today or day > today + timedelta(days=BOOKING_HORIZON_DAYS):
        return []

    duration = int(service.duration_minutes)
    step = slot_step_minutes(service)

    work_start = _combine_local(day, time(WORK_START_HOUR, 0))
    work_end = _combine_local(day, time(WORK_END_HOUR, 0))
    last_start = work_end - timedelta(minutes=duration)
    if last_start < work_start:
        return []

    busy = busy_intervals_for_doctor(doctor, day)
    now = timezone.now()
    buffer_cutoff = (
        now + timedelta(minutes=BUFFER_MINUTES) if day == today else None
    )

    slots: list[tuple[datetime, str]] = []
    t = work_start
    while t <= last_start:
        slot_end = t + timedelta(minutes=duration)
        if slot_end > work_end:
            break

        if buffer_cutoff is not None and t < buffer_cutoff:
            t += timedelta(minutes=step)
            continue

        conflict = False
        for b_start, b_end in busy:
            if intervals_overlap(t, slot_end, b_start, b_end):
                conflict = True
                break
        if not conflict:
            label = timezone.localtime(t).strftime('%H:%M')
            slots.append((t, label))

        t += timedelta(minutes=step)

    return slots


def slot_values_for_json(doctor: Doctor, service: Service, day: date) -> list[dict]:
    return [
        {'value': dt.isoformat(), 'label': label}
        for dt, label in available_slots(doctor, service, day)
    ]


def is_slot_available(doctor: Doctor, service: Service, starts_at: datetime) -> bool:
    """Проверка перед сохранением (гонки, подделка POST)."""
    if not timezone.is_aware(starts_at):
        starts_at = timezone.make_aware(starts_at)
    local = timezone.localtime(starts_at)
    day = local.date()
    allowed = {dt for dt, _ in available_slots(doctor, service, day)}
    return starts_at in allowed
