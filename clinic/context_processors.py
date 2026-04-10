from django.db.models import Prefetch

from .models import NavMenuItem, Service, SiteBranding

_NAV_SERVICES_LIMIT = 12


def clinic_nav(request):
    child_qs = NavMenuItem.objects.filter(is_active=True).order_by('sort_order', 'pk')
    nav_menu_roots = (
        NavMenuItem.objects.filter(parent__isnull=True, is_active=True)
        .prefetch_related(Prefetch('children', queryset=child_qs))
        .order_by('sort_order', 'pk')
    )
    return {
        'nav_services': Service.objects.filter(is_active=True).order_by('name')[
            :_NAV_SERVICES_LIMIT
        ],
        'site_branding': SiteBranding.load(),
        'nav_menu_roots': nav_menu_roots,
    }
