from common.mixins import is_mechanic


def roles(request):
    return {'is_mechanic': is_mechanic(request.user)}
