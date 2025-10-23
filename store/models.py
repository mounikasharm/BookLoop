from django.db import models
from django.contrib.auth.models import User


class Customer(models.Model):
    user  = models.OneToOneField(User, null=True, blank=True, on_delete=models.CASCADE)
    name  = models.CharField(max_length=200, null=True)
    email = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Product(models.Model):
    name    = models.CharField(max_length=200)
    price   = models.FloatField()
    digital = models.BooleanField(default=False, null=True, blank=True)
    image   = models.ImageField(null=True, blank=True)

    def __str__(self):
        return self.name

    @property
    def imageURL(self):
        try:
            return self.image.url
        except:
            return ""


class Order(models.Model):
    customer       = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    date_ordered   = models.DateTimeField(auto_now_add=True)
    complete       = models.BooleanField(default=False)
    transaction_id = models.CharField(max_length=100, null=True)

    def __str__(self):
        return str(self.id)

    @property
    def shipping(self):
        return any(not i.product.digital for i in self.orderitem_set.all())

    @property
    def get_cart_total(self):
        return sum(i.get_total for i in self.orderitem_set.all())

    @property
    def get_cart_items(self):
        return sum(i.quantity for i in self.orderitem_set.all())


class OrderItem(models.Model):
    product    = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    order      = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    quantity   = models.IntegerField(default=0, null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    @property
    def get_total(self):
        return self.product.price * self.quantity


class ShippingAddress(models.Model):
    customer   = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True)
    order      = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    address    = models.CharField(max_length=200)
    city       = models.CharField(max_length=200)
    state      = models.CharField(max_length=200)
    zipcode    = models.CharField(max_length=200)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.address


# ──────────────────────────────────────────────
#  NEW ➜  Model for old books submitted by user
# ──────────────────────────────────────────────
class OldBook(models.Model):
    CONDITION_CHOICES = [
        ("NEW", "Like New"),
        ("GOOD", "Good"),
        ("FAIR", "Fair"),
        ("POOR", "Poor"),
    ]

    customer     = models.ForeignKey(Customer, related_name="old_books",
                                     on_delete=models.CASCADE)
    title        = models.CharField(max_length=120)
    author       = models.CharField(max_length=120, blank=True)
    price        = models.FloatField(help_text="Your estimate of the book’s value in ₹")
    condition    = models.CharField(max_length=10, choices=CONDITION_CHOICES)
    image        = models.ImageField(upload_to="old_books/", blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} – {self.customer.name}"
