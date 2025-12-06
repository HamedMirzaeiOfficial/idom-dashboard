from django import template

register = template.Library()

@register.filter
def range_filter(value):
    return range(value)


@register.filter
def split_price(price):
    """
    Custom template filter to split the price into groups of three numbers.
    """
    # Convert the price to string to handle non-integer prices
    price_str = str(price)
    # Split the price into groups of three from the right
    parts = []
    while price_str:
        parts.append(price_str[-3:])
        price_str = price_str[:-3]
    # Reverse the order of parts and join them with comma
    return ','.join(reversed(parts))


@register.filter
def get_range(value):
    """
    Returns a range based on the value.
    """
    return range(int(value))

@register.filter
def get_empty_range(value):
    """
    Returns a range of empty stars based on the value.
    """
    return range(5 - int(value))