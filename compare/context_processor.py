from .models import CompareList
from django.shortcuts import redirect

def compare_list_count(request):
    if not request.user.is_authenticated:
        compare_list_count = 0
    else:
        try:
            compare = CompareList.objects.filter(user=request.user).last()
            if compare:
                compare_list_count = compare.compare_items.count()
            else:
                compare_list_count = 0
        except Exception as e:
            # Handle any exceptions here and set a default value
            compare_list_count = 0

    return {'compare_list_count': compare_list_count}
