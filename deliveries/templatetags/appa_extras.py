from django import template

register = template.Library()

# Map a delivery status to a badge colour class.
_TONE = {
    'requested': 'gray',
    'accepted': 'indigo',
    'picked_up': 'amber',
    'in_transit': 'amber',
    'delivered': 'green',
    'cancelled': 'red',
}


@register.filter
def status_tone(status):
    return _TONE.get(status, 'gray')


@register.filter
def get_item(mapping, key):
    """Look up ``mapping[key]`` in a template (dict access with a variable key)."""
    try:
        return mapping.get(key)
    except AttributeError:
        return None
