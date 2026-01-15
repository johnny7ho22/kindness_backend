from django.db import models
from django.contrib.auth.models import AbstractUser


#User
class UserInfo(AbstractUser):

    address = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)

    TYPE_CHOICES = [
        ('Helper', 'Helper'),
        ('Recipient', 'Recipient'),
        ('Admin', 'Admin')
    ]
    
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    create_date = models.DateField(auto_now_add=True) #auto_now_add : 建立時自動填入今天日期


#Story
class Story(models.Model):
    author = models.ForeignKey(UserInfo, on_delete=models.CASCADE, related_name="get_story")
    title = models.CharField(max_length=100)
    content = models.TextField()
    photo = models.CharField(max_length= 100, null=True,blank=True)
    story_type = models.CharField(max_length=10, null=True,blank=True)
    create_date = models.DateTimeField(auto_now_add=True)


#Product
class Product(models.Model):
    name = models.CharField(max_length=20)
    price = models.IntegerField()

    TYPE_CHOICES = [
        ('Food', 'Food'),
        ('Cloth', 'Cloth'),
        ('Housing', 'Housing'),
        ('Transportation', 'Transportation'),
    ]

    type = models.CharField(max_length=100, choices=TYPE_CHOICES)


#Order
class Order(models.Model):

    helper = models.ForeignKey(UserInfo, on_delete=models.CASCADE, related_name="get_helper_order")
    recipient = models.ForeignKey(UserInfo, on_delete=models.CASCADE)
    create_date = models.DateTimeField(auto_now_add=True)


#OrderDetail
class OrderDetail(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="get_order_detail")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['order_id', 'product_id'], name='unique_order_product') #設定(order_id, product_id)為唯一索引，避免一筆訂單有重複的商品id，name則是為這個約束命名
        ]


#Require
class Require(models.Model):
    recipient = models.ForeignKey(UserInfo, on_delete=models.CASCADE, related_name="get_recipient_require")
    create_date = models.DateTimeField(auto_now_add=True)


#RequireDetail
class RequireDetail(models.Model):
    require = models.ForeignKey(Require, on_delete=models.CASCADE, related_name="get_require_detail")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['require_id', 'product_id'], name='require_order_product') #設定(require_id, product_id)為唯一索引，避免一筆需求單有重複的商品id，name則是為這個約束命名
        ]



