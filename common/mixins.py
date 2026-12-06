from django.contrib.auth.mixins import UserPassesTestMixin


def is_mechanic(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name='Mechanics').exists())


class MechanicRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return is_mechanic(self.request.user)
