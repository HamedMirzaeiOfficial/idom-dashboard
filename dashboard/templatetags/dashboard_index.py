from django import template
from jalali_date import datetime2jalali, date2jalali
register = template.Library()

from products.models import Product


@register.filter
def get_product_title(product_id):
    product = Product.objects.values('product_title').filter(product_id=product_id)
    if product:
        return product[0]['product_title']
    return '---'


@register.filter
def get_state(state_in_db):
    if state_in_db == 'هرمزگان':
        return 'ir-hg'

    elif state_in_db == 'کهگیلویه و بویراحمد':
        return 'ir-kb'

    elif state_in_db == 'فارس':
        return 'ir-fa'

    elif state_in_db == 'اصفهان':
        return 'ir-es'

    elif state_in_db == 'سمنان':
        return 'ir-sm'

    elif state_in_db == 'گلستان':
        return 'ir-go'

    elif state_in_db == 'مازندران':
        return 'ir-mn'

    elif state_in_db == 'تهران':
        return 'ir-th'

    elif state_in_db == 'مرکزی':
        return 'ir-mk'

    elif state_in_db == 'یزد':
        return 'ir-ya'

    elif state_in_db == 'چهارمحال و بختیاری':
        return 'ir-cm'

    elif state_in_db == 'خوزستان':
        return 'ir-kz'

    elif state_in_db == 'لرستان':
        return 'ir-lo'

    elif state_in_db == 'ایلام':
        return 'ir-il'

    elif state_in_db == 'اردبیل':
        return 'ir-ar'

    elif state_in_db == 'قم':
        return 'ir-qm'

    elif state_in_db == 'همدان':
        return 'ir-hd'

    elif state_in_db == 'زنجان':
        return 'ir-za'

    elif state_in_db == 'قزوین':
        return 'ir-qz'

    elif state_in_db == 'آذربایجان غربی':
        return 'ir-wa'

    elif state_in_db == 'آذربایجان شرقی':
        return 'ir-ea'

    elif state_in_db == 'کرمانشاه':
        return 'ir-bk'

    elif state_in_db == 'گیلان':
        return 'ir-gi'

    elif state_in_db == 'کردستان':
        return 'ir-kd'

    elif state_in_db == 'خراسان جنوبی':
        return 'ir-kj'

    elif state_in_db == 'خراسان رضوی':
        return 'ir-kv'

    elif state_in_db == 'خراسان شمالی':
        return 'ir-ks'

    elif state_in_db == 'زاهدان':
        return 'ir-sb'

    elif state_in_db == 'کرمان':
        return 'ir-ke'

    elif state_in_db == 'البرز':
        return 'ir-al'

    elif state_in_db == 'بوشهر':
        return 'ir-bs'
    
    else:
        return state_in_db


@register.filter
def convert_to_jalali(date):
    try:
        jalali_date = datetime2jalali(date).strftime('%Y/%m/%d')
    except:
        jalali_date = date
    return jalali_date
