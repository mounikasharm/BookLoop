from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import json, datetime

from .models import *
from .utils import cartData, guestOrder
from .forms import CustomUserCreationForm, OldBookForm


# ─────────────────────────────────────
# STORE PAGE
# ─────────────────────────────────────
def store(request):
    data = cartData(request)
    context = {
        "products":  Product.objects.all(),
        "cartItems": data["cartItems"],
    }
    return render(request, "store/store.html", context)


# ─────────────────────────────────────
# CART PAGE  (discount included)
# ─────────────────────────────────────
@login_required                # we need the customer id for discount
def cart(request):
    data = cartData(request)
    cartItems = data["cartItems"]
    order     = data["order"]
    items     = data["items"]

    # --- Gather old‑book data for this customer ----------------------------
    old_books = OldBook.objects.filter(customer=request.user.customer)
    old_total = sum(ob.price for ob in old_books)
    discount  = round(old_total * 0.40, 2)
    grand_total = max(0, order.get_cart_total - discount)
    # -----------------------------------------------------------------------

    context = {
        "items":       items,
        "order":       order,
        "cartItems":   cartItems,
        "old_books":   old_books,
        "old_total":   old_total,
        "discount":    discount,
        "grand_total": grand_total,
    }
    return render(request, "store/cart.html", context)


# ─────────────────────────────────────
# CHECKOUT PAGE
# ─────────────────────────────────────
@login_required
def checkout(request):
    data = cartData(request)
    items = data["items"]

    # same discount logic as in cart ----------------------------------------
    old_books = OldBook.objects.filter(customer=request.user.customer)
    old_total = sum(ob.price for ob in old_books)
    discount  = round(old_total * 0.40, 2)
    grand_total = max(0, data["order"].get_cart_total - discount)
    # -----------------------------------------------------------------------

    context = {
        "items":    items,
        "order":    data["order"],
        "cartItems": data["cartItems"],
        "shipping": any(not i.product.digital for i in items),
        "discount": discount,
        "grand_total": grand_total,
    }
    return render(request, "store/checkout.html", context)


# ─────────────────────────────────────
# UPDATE CART ITEMS  (AJAX)
# ─────────────────────────────────────
@login_required
def updateItem(request):
    data = json.loads(request.body)
    product = Product.objects.get(id=data["productId"])
    order, _ = Order.objects.get_or_create(customer=request.user.customer, complete=False)
    orderItem, _ = OrderItem.objects.get_or_create(order=order, product=product)

    if data["action"] == "add":
        orderItem.quantity += 1
    elif data["action"] == "remove":
        orderItem.quantity -= 1

    if orderItem.quantity <= 0:
        orderItem.delete()
    else:
        orderItem.save()

    return JsonResponse("Item updated", safe=False)


# ─────────────────────────────────────
# PROCESS ORDER  (verify discount)
# ─────────────────────────────────────
@login_required
def processOrder(request):
    transaction_id = datetime.datetime.now().timestamp()
    data = json.loads(request.body)

    customer = request.user.customer
    order, _ = Order.objects.get_or_create(customer=customer, complete=False)

    # Calculate server‑side grand total again
    old_books   = OldBook.objects.filter(customer=customer)
    old_total   = sum(ob.price for ob in old_books)
    discount    = round(old_total * 0.40, 2)
    grand_total = max(0, order.get_cart_total - discount)

    # Client must send grand_total in the form
    if float(data["form"]["total"]) != float(grand_total):
        return JsonResponse("Total mismatch – refresh and try again", status=400)

    order.transaction_id = transaction_id
    order.complete = True
    order.save()

    # optional: mark old books as “used” or delete them
    old_books.delete()

    if any(not i.product.digital for i in order.orderitem_set.all()):
        ShippingAddress.objects.create(
            customer = customer,
            order    = order,
            address  = data["shipping"]["address"],
            city     = data["shipping"]["city"],
            state    = data["shipping"]["state"],
            zipcode  = data["shipping"]["zipcode"],
            country  = data["shipping"].get("country", ""),
        )

    return JsonResponse("Payment submitted", safe=False)


# ─────────────────────────────────────
# AUTHENTICATION  (unchanged parts cut)
# ─────────────────────────────────────
# ... loginPage, logoutUser, registerPage ...


# ─────────────────────────────────────
# ADD OLD BOOK PAGE
# ─────────────────────────────────────
@login_required
def add_old_book(request):
    if request.method == "POST":
        form = OldBookForm(request.POST, request.FILES)
        if form.is_valid():
            ob          = form.save(commit=False)
            ob.customer = request.user.customer
            ob.save()
            messages.success(request, "Book submitted for discount!")
            return redirect("cart")
    else:
        form = OldBookForm()

    return render(request, "store/add_old_book.html", {"form": form})
# ─────────────────────────────────────
# AUTHENTICATION  (simple versions)
# ─────────────────────────────────────
from django.contrib.auth.forms import AuthenticationForm   # add near other imports

def loginPage(request):
    """
    Render login form and authenticate user.
    """
    if request.user.is_authenticated:
        return redirect("store")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("store")
        messages.error(request, "Incorrect username or password")

    return render(request, "store/login.html")


def logoutUser(request):
    """
    Log the user out.
    """
    logout(request)
    return redirect("login")


def registerPage(request):
    """
    Register a new account with CustomUserCreationForm.
    """
    if request.user.is_authenticated:
        return redirect("store")

    form = CustomUserCreationForm()
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # create linked Customer profile
            Customer.objects.create(user=user, name=user.username)
            messages.success(request, f"Account created for {user.username}")
            return redirect("login")

    return render(request, "store/register.html", {"form": form})

