from django.db.models import Prefetch

from .models import NavMenuItem, Service, ServiceBranch, SiteBranding
from .service_groups import build_service_groups


def clinic_nav(request):
    child_qs = NavMenuItem.objects.filter(is_active=True).order_by('sort_order', 'pk')
    nav_menu_roots = (
        NavMenuItem.objects.filter(parent__isnull=True, is_active=True)
        .prefetch_related(Prefetch('children', queryset=child_qs))
        .order_by('sort_order', 'pk')
    )
    branches = ServiceBranch.objects.filter(is_active=True).order_by('sort_order', 'name')
    rows = list(
        Service.objects.filter(is_active=True)
        .select_related('branch')
        .order_by('name')
    )
    nav_service_groups = build_service_groups(rows, branches)

    return {
        'nav_service_groups': nav_service_groups,
        'site_branding': SiteBranding.load(),
        'nav_menu_roots': nav_menu_roots,
    }
