from decimal import Decimal, InvalidOperation

from django import template
from django.utils.formats import number_format

register = template.Library()


@register.filter
def format_rub(value):
    """Цена в рублях: целые без копеек, дробные — до 2 знаков; суффикс ₽."""
    if value is None or value == '':
        return ''
    try:
        num = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return str(value)
    if num % 1 == 0:
        disp = number_format(int(num), decimal_pos=0, use_l10n=True)
    else:
        disp = number_format(num.normalize(), decimal_pos=2, use_l10n=True)
    return f'{disp} ₽'
