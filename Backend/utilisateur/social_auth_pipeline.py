from django.contrib.auth import get_user_model

User = get_user_model()

def associate_by_email(backend, details, user=None, *args, **kwargs):
    """
    Automatically link the social account to an existing user if the email matches.
    """
    email = details.get('email')

    # If no user is provided and the email exists in the database, link it
    if user is None and email:
        try:
            user = User.objects.get(email=email)
            return {'user': user}  # Link the social account to the existing user
        except User.DoesNotExist:
            pass  # Allow the process to continue for new users
