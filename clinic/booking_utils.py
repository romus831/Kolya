"""Правила записи: какие врачи допустимы для услуги по направлениям (веткам)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.db.models import Count

if TYPE_CHECKING:
    from .models import Doctor, Service


def doctors_for_service(service: Service | None):
    """QuerySet активных врачей, которые могут оказывать услугу (по веткам)."""
    from .models import Doctor

    base = Doctor.objects.filter(is_active=True)
    if service is None or service.branch_id is None:
        return base.order_by('last_name', 'first_name', 'patronymic')

    bid = service.branch_id
    universal_ids = base.annotate(_branch_count=Count('branches')).filter(
        _branch_count=0,
    ).values_list('pk', flat=True)
    linked_ids = base.filter(branches__pk=bid).values_list('pk', flat=True)
    ids = list(set(universal_ids) | set(linked_ids))
    if not ids:
        return base.none()
    return base.filter(pk__in=ids).order_by('last_name', 'first_name', 'patronymic')


def doctor_allowed_for_service(doctor: Doctor | None, service: Service | None) -> bool:
    if doctor is None or service is None:
        return True
    if not doctor.is_active:
        return False
    return doctors_for_service(service).filter(pk=doctor.pk).exists()
