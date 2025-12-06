# yourapp/context_processors.py



def profile_orders_context(request):
    if request.user.is_authenticated:
        # Filter orders based on different shipping statuses
        paid_orders = request.user.orders.filter(shipping_status='Paid')
        waiting_payment_orders = request.user.orders.filter(shipping_status='Waiting Payment')
        posted_orders = request.user.orders.filter(shipping_status='Posted')
        delivered_orders = request.user.orders.filter(shipping_status='Delivered')
        returned_orders = request.user.orders.filter(shipping_status='Returned')
        canceled_orders = request.user.orders.filter(shipping_status='Canceled')

        # Create a context dictionary with filtered orders
        context = {
            'paid_orders': paid_orders,
            'waiting_payment_orders': waiting_payment_orders,
            'posted_orders': posted_orders,
            'delivered_orders': delivered_orders,
            'returned_orders': returned_orders,
            'canceled_orders': canceled_orders,
        }

        return context
    else:
        return {}  # Return an empty context if the user is not authenticated
