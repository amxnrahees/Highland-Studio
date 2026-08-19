from django.conf import settings
from django.core import signing
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from common.constants.accounts import REFRESH_TOKEN_COOKIE_NAME

from .emails import send_reset_password_email, send_verification_email
from .models import User
from .serializers import (
    ChangePasswordSerializer,
    CookieTokenRefreshSerializer,
    CurrentUserSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    ResendVerificationSerializer,
)
from .tokens import (
    create_token_pair,
    verify_email_verification_token,
)


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.data.get("token")

        if not token:
            return Response(
                {"detail": "Verification token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user_id = verify_email_verification_token(token)
            user = User.objects.get(pk=user_id)
        except (
            signing.BadSignature,
            signing.SignatureExpired,
            User.DoesNotExist,
        ):
            return Response(
                {"detail": "Invalid or expired verification token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if user.is_email_verified:
            return Response(
                {"detail": "Email is already verified."},
                status=status.HTTP_200_OK,
            )

        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])

        return Response(
            {"detail": "Email verified successfully."},
            status=status.HTTP_200_OK,
        )


class ResendVerificationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResendVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        user = User.objects.filter(email=email).first()

        if user and not user.is_email_verified:
            send_verification_email(user)

        return Response(
            {
                "detail": (
                    "If an account exists for this email, "
                    "a verification email has been sent."
                )
            }
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        access_token, refresh_token = create_token_pair(user)

        response = Response(
            {"access": access_token},
            status=status.HTTP_200_OK,
        )

        response.set_cookie(
            key=REFRESH_TOKEN_COOKIE_NAME,
            value=refresh_token,
            httponly=settings.AUTH_REFRESH_COOKIE_HTTP_ONLY,
            secure=settings.AUTH_REFRESH_COOKIE_SECURE,
            samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
            max_age=settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds(),
        )

        return response


class TokenRefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CookieTokenRefreshSerializer(
            data={},
            context={"request": request},
        )

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError:
            return Response(
                {"detail": "Token is invalid."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        response = Response(
            {"access": serializer.validated_data["access"]},
            status=status.HTTP_200_OK,
        )

        if "refresh" in serializer.validated_data:
            refresh_token = serializer.validated_data["refresh"]

            response.set_cookie(
                key=REFRESH_TOKEN_COOKIE_NAME,
                value=refresh_token,
                httponly=settings.AUTH_REFRESH_COOKIE_HTTP_ONLY,
                secure=settings.AUTH_REFRESH_COOKIE_SECURE,
                samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
                max_age=int(
                    settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()
                ),
            )

        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.COOKIES.get(REFRESH_TOKEN_COOKIE_NAME)

        response = Response(
            {"detail": "Logged out successfully."},
            status=status.HTTP_200_OK,
        )

        if not refresh_token:
            response.delete_cookie(
                key=REFRESH_TOKEN_COOKIE_NAME,
                samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
            )
            return response

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()

        except TokenError:
            pass

        response.delete_cookie(
            key=REFRESH_TOKEN_COOKIE_NAME,
            samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
        )

        return response


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = CurrentUserSerializer(request.user)

        return Response(serializer.data, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},
        )

        serializer.is_valid(raise_exception=True)

        serializer.save()

        return Response(
            {"detail": ("Password changed successfully.")}, status=status.HTTP_200_OK
        )


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        user = User.objects.filter(email=email, is_active=True).first()

        if user:
            send_reset_password_email(user)

        return Response(
            {
                "detail": (
                    "If an account exists with this email, "
                    "password reset instructions have been sent."
                )
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"detail": "Password reset successfully."}, status=status.HTTP_200_OK
        )
