from django.shortcuts import redirect

class AdminAccessMiddleware:
    """
    Redirect non-superusers away from /admin/ to /app/
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only intercept /admin/ URLs
        if request.path.startswith('/admin/'):
            user = request.user
            if not user.is_authenticated:
                # If not logged in, send to login page
                return redirect('/login/')
            elif not user.is_superuser:
                # If logged in but not superuser, redirect to dashboard
                return redirect('/app/')

        response = self.get_response(request)
        return response