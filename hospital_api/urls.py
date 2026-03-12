from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from api.views import CustomTokenObtainPairView, TokenDecodeView

urlpatterns = [
    path('admin/', admin.site.urls),

    # JWT Auth endpoints
    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/decode/', TokenDecodeView.as_view(), name='token_decode'),

    # API routes
    path('api/', include('api.urls')),
]
