from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("STUDENT", "Student"),
        ("TEACHER", "Teacher"),
    ]

    user= models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role= models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
    )

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
class FoodItem(models.Model):
    name= models.CharField(max_length=100)
    description= models.TextField(blank=True)
    category= models.CharField(max_length=50, default="Other")
    price= models.DecimalField(max_digits=8, decimal_places=2)
    is_available= models.BooleanField(default=True)

    def __str__(self):
        return self.name
class Order(models.Model):
    ORDER_TYPES= [
        ("TAKEAWAY","Takeaway"),
        ("DINE_IN","Dine-in"),
    ]
    ORDER_STATUS= [
        ("PENDING", "Pending"),
        ("PREPARING", "Preparing"),
        ("READY", "Ready"),
        ("COMPLETED", "Completed"),
    ]

    student= models.ForeignKey(
        User,on_delete=models.CASCADE,related_name="canteen_orders"
    )
    order_type= models.CharField(max_length=10, choices=ORDER_TYPES)
    table_number= models.PositiveIntegerField(null=True, blank=True)
    total_amount= models.DecimalField(max_digits=10, decimal_places=2)
    status= models.CharField(
        max_length=10, choices=ORDER_STATUS, default="PENDING"
    )
    created_at= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}-{self.student.username}"


class OrderItem(models.Model):
    order= models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items"
    )
    food_item= models.ForeignKey(FoodItem, on_delete=models.PROTECT)
    quantity= models.PositiveIntegerField()
    price= models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.food_item.name} x {self.quantity}"

    @property
    def subtotal(self):
        return self.price * self.quantity

