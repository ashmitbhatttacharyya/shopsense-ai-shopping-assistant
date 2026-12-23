from django.contrib.auth.models import User
from django.db import models
from django.db.models import Avg


ART = {"headphone": "headphones", "laptop": "laptop", "phone": "phone", "foot": "shoe", "watch": "watch", "kitchen": "kitchen"}


def art_key(name):
    n = name.lower()
    return next((v for k, v in ART.items() if k in n), "box")


class Category(models.Model):
    category_name = models.CharField(max_length=60)
    icon = models.CharField(max_length=8, default="🛍️")

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.category_name

    @property
    def hue(self):
        return (self.id * 47 + 200) % 360

    @property
    def art(self):
        return art_key(self.category_name)


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    brand = models.CharField(max_length=60)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=10)
    emoji = models.CharField(max_length=8, default="📦", help_text="Shown when no image is set")
    image_url = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.title

    @property
    def rating(self):
        v = self.review_set.aggregate(a=Avg("rating"))["a"]
        return round(v, 1) if v else 0

    @property
    def hue(self):
        return (self.id * 53 + 210) % 360

    @property
    def art(self):
        return art_key(self.category.category_name)


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, default="placed",
                              choices=[("placed", "placed"), ("shipped", "shipped"), ("delivered", "delivered")])
    address = models.TextField(blank=True)
    ordered_on = models.DateTimeField(auto_now_add=True)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    qty = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)


class ChatLog(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    query_text = models.CharField(max_length=300)
    intent = models.CharField(max_length=30)
    category = models.CharField(max_length=60, blank=True)
    reply_text = models.TextField()
    matched = models.IntegerField(default=0)
    asked_on = models.DateTimeField(auto_now_add=True)


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comment = models.CharField(max_length=300, blank=True)
