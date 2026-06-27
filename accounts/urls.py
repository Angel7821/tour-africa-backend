from django.urls import path
from .views import UserRegisterView, UserLoginView, user_logout_view,verify_email,PasswordResetConfirmView,PasswordResetRequestView
from rest_framework_simplejwt.views import TokenRefreshView,TokenObtainPairView

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="register"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", user_logout_view, name="logout"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("verify-email/<str:uid>/<str:token>/", verify_email, name="verify-email"),
    path("password-reset-request/", PasswordResetRequestView.as_view(), name= 'password-reset-request'),
    path("password-reset-confirm/<str:uid>/<str:token>/", PasswordResetConfirmView.as_view(),name='password-reset-confirm'),
    
]
