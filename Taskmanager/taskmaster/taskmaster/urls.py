from django.contrib import admin
from django.urls import path, include
from main.views import RoleBasedLoginView
from main.api import router as api_router
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth.views import LogoutView

class MyLogoutView(LogoutView):
    http_method_names = ['get', 'post']

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # App (employee dashboard)
    path('app/', include('main.urls')),

    # Authentication
    path('', RoleBasedLoginView.as_view(), name='login'),   # root = login
    path('login/', RoleBasedLoginView.as_view(), name='login'),
    path('logout/', MyLogoutView.as_view(), name='logout'),

    # API
    path('api/', include(api_router.urls)),
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
