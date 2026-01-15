from rest_framework import serializers
from .models import Story, Product, UserInfo, Require, RequireDetail, Order, OrderDetail

# Serializer 會把 Model 轉成 JSON

#User的Serializer
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserInfo
        fields = '__all__'

#Story的Serializer
class StorySerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)

    class Meta:
        model = Story
        fields = ['id', 'title', 'content', 'photo', 'story_type', 'create_date','author_id','author_name']

#Product的serializer
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


#Require的serializer
class RequireSerializer(serializers.ModelSerializer):
    class Meta:
        model = Require
        fields = ['id','recipient', 'create_date']

#RequireDetail的serializer
class RequireDetailSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    class Meta:  
        model = RequireDetail
        fields = ['id','product', 'quantity']


#Order的serializer
class OrderSerializer(serializers.ModelSerializer):
    recipient = UserSerializer(read_only=True)
    helper = UserSerializer(read_only=True)
    class Meta:
        model = Order
        fields = ['id','recipient',"helper",'create_date']

#OrderDetail的serializer
class OrderDetailSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    class Meta:  
        model = OrderDetail
        fields = ['id','order','product','quantity']