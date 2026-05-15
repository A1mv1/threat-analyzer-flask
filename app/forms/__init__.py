"""Пакет WTForms-форм."""
from .auth import LoginForm, RegisterForm
from .upload import UploadCSVForm
from .profile import ProfileForm

__all__ = ["LoginForm", "RegisterForm", "UploadCSVForm", "ProfileForm"]
