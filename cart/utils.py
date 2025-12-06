from django.contrib.sessions.models import Session
from django.utils import timezone
from accounts.models import User
from django.contrib.sessions.backends.db import SessionStore


def get_cart_data_from_session(session_key):
    try:
        session = SessionStore(session_key=session_key)
        return session.get('cart')  # Assuming 'cart' is the session key for cart data
    except KeyError:
        return None


def get_users_with_full_cart():
    # Get all active sessions
    sessions = Session.objects.filter(expire_date__gte=timezone.now())

    users_with_full_carts = []

    for session in sessions:
        session_data = session.get_decoded()  # Deserialize session data

        # Check if 'cart' is in session
        cart_data = session_data.get('cart', None)

        if cart_data:  # If cart data exists
            user_id = session_data.get('_auth_user_id')  # Get user id from session
            if user_id:
                try:
                    user = User.objects.get(id=user_id)
                    # Add the user to the list if their cart is "full"
                    if len(cart_data.keys()) > 0:  # Example condition for a "full" cart
                        users_with_full_carts.append(user)
                except User.DoesNotExist:
                    continue

    return users_with_full_carts
