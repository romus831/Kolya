from decimal import Decimal, InvalidOperation

from django import template
from django.utils.formats import number_format

register = template.Library()


@register.filter
def format_rub(value):
    """Цена в рублях с разделителями по локали (ru-RU)."""
    if value is None or value == '':
        return ''
    try:
        num = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return str(value)
    return f'{number_format(num, decimal_pos=2, use_l10n=True)} ₽'
