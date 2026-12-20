from django import template

register = template.Library()


@register.filter
def safe_years(text, years):
    return (text or '').replace('{years}', str(years))
