from django import template

register = template.Library()


@register.filter
def add_class(field, css):
    return field.as_widget(attrs={'class': css})


@register.filter
def euro(value):
    return f'{value:.2f} €'


@register.inclusion_tag('partials/status_badge.html')
def status_badge(recommendation):
    return {'recommendation': recommendation}
