from django.contrib import admin
from django.urls import path

# ✅ add these two lines
from django.conf import settings
from django.conf.urls.static import static

from store import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.store, name="store"),
    path("cart/", views.cart, name="cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("update_item/", views.updateItem, name="update_item"),
    path("process_order/", views.processOrder, name="process_order"),
    path("login/", views.loginPage, name="login"),
    path("logout/", views.logoutUser, name="logout"),
    path("register/", views.registerPage, name="register"),
    path("add-old-book/", views.add_old_book, name="add_old_book"),
]

# ✅ this now works because settings & static are in scope
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
