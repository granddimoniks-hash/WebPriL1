"""
Корневой URLconf проекта labequip.

Корневой адрес и все ЧПУ приложения подключаются здесь.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Все маршруты приложения подключаются в корень сайта.
    path("", include("equipment.urls")),
]
