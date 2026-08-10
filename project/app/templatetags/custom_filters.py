from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Достаёт элемент словаря по ключу"""
    if dictionary and key in dictionary:
        return dictionary.get(key)
    return None
