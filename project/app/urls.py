from django.urls import path

from app import views

urlpatterns = [
    path("", views.home, name="home"),
    # Публичный каталог банкетных залов
    path("halls/", views.halls_list, name="halls_list"),
    path("halls/<int:banquet_hall_id>/", views.banquet_hall_detail, name="banquet_hall_detail"),
    # Календарь бронирования зала
    path("calendar/<int:hall_id>/", views.calendar_view, name="calendar"),
    path(
        "calendar/<int:hall_id>/<int:year>/<int:month>/",
        views.calendar_view,
        name="calendar_specific",
    ),
    path(
        "book/<int:hall_id>/<int:year>/<int:month>/<int:day>/",
        views.book_view,
        name="book",
    ),
]
