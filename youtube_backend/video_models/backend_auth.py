from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class AuthBackend(ModelBackend):
    def authenticate(self, request, **kwargs):
        user = get_user_model()

        try:
            username = kwargs.get('username', None)
            if username is None:
                username = kwargs.get('username', None)
            user = user.objects.get(username=username)
            if user.check_password(kwargs.get('password', None)):
                return user

        except user.DoesNotExist:
            return None
        return None
