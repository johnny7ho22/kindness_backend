from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Story,Product, UserInfo, Require, Order, OrderDetail
from .serializers import StorySerializer, ProductSerializer, RequireDetailSerializer, OrderSerializer, OrderDetailSerializer,UserSerializer
from django.db import DatabaseError #當你對資料庫操作時，如果發生錯誤（SQL 問題、連線問題、超時等），Django 會丟出 DatabaseError 或它的子類別。
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate #接收帳號密碼（或其他認證資訊），檢查資料庫中是否存在對應使用者，驗證密碼是否正確，如果成功，回傳 User 物件，如果失敗，回傳 None
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication

class UserInfoList(APIView):
    authentication_classes = [TokenAuthentication]   # 啟用 token 認證
    permission_classes = [IsAuthenticated]           # 必須登入才能存取

    def get(self, request):
        try:
            serializer = UserSerializer(request.user)
            return Response({
                "code" : 0,
                "message" : "success",
                "data" : serializer.data  
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'code' : 1,
                'message' : '資料庫錯誤',
                "error" : str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        
        
class Login(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)        

        serializer = UserSerializer(user)

        if user:
            token, created = Token.objects.get_or_create(user=user)
            print("驗證碼:", token.key)
            return Response({
                "code": 0,
                "message": "Login success",
                "data": {
                    "token": token.key, #token值
                    "user": serializer.data
                }
            })
        else:
            return Response({
                "code": 1,
                "message": "錯誤的帳號或密碼"
            }, status=status.HTTP_401_UNAUTHORIZED)
        
#登出       
class Logout(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # 刪掉使用者的 token
        user = request.user
        Token.objects.filter(user=user).delete()
        return Response({
            "code": 0,
            "message": "登出成功",
            "data" : {"msg":"ok"}
        }, status=status.HTTP_200_OK)
    

class StoryList(APIView):
    def get(self, request):
        try:
            stories = Story.objects.select_related('author').all()
            print("故事:",stories)
            #使用 DRF 的序列化器 (Serializer) 將資料庫物件轉成 Python dict
            #many=True → 表示 articles 是一個 QuerySet（多筆資料），序列化器會把每個物件都轉成 dict
            #serializer.data → 只是把 Django Model 物件轉成 Python dict/list，方便後續處理。
            #真正轉成 JSON 是在回傳Response給前端的時候：
            serializer = StorySerializer(stories, many=True) 
            return Response({
                "code" : 0,
                "message" : "success",
                "data" : serializer.data  
            }, status=status.HTTP_200_OK)
        except DatabaseError as e:
            return Response({
                'code' : 1,
                'message' : '資料庫錯誤',
                "error" : str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class ProductList(APIView):
    def get(self, request):
        try:
            products = Product.objects.all()
            print("商品:",products)
            #使用 DRF 的序列化器 (Serializer) 將資料庫物件轉成 Python dict
            #many=True → 表示 articles 是一個 QuerySet（多筆資料），序列化器會把每個物件都轉成 dict
            #serializer.data → 最終可直接返回給前端的 JSON 資料
            serializer = ProductSerializer(products, many=True) 
            return Response({
                "code" : 0,
                "message" : "success",
                "data" : serializer.data 
            }, status=status.HTTP_200_OK)
        except DatabaseError as e:
            return Response({
                'code' : 1,
                'message' : '資料庫錯誤',
                "error" : str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class RecipientRequireList(APIView):
    authentication_classes = [TokenAuthentication]   # 啟用 token 認證
    permission_classes = [IsAuthenticated]           # 必須登入才能存取
    def get(self, request, recipient_id):
        try:
            recipient = UserInfo.objects.get(id = recipient_id) #取得受助者object
            require = Require.objects.get(recipient_id =recipient.id) #取得受助者的需求單object

            require_detail = require.get_require_detail.all()

            serializer = RequireDetailSerializer(require_detail, many = True)

            data = {}
            data["recipient_info"] = {"recipient_id": recipient.id, "recipient_name":recipient.username}
            data["recipient_require"] = serializer.data

            return Response({
                "code" : 0,
                "message": "success",
                "data": data
            }, status=status.HTTP_200_OK)
        except DatabaseError as e:
            return Response({
                "code" : 1,
                "message" : "資料庫錯誤",
                "error" : str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
   

class OrderList(APIView):
    authentication_classes = [TokenAuthentication]   # 啟用 token 認證
    permission_classes = [IsAuthenticated]           # 必須登入才能存取
    def get(self, request):
        try: 
            user = request.user

            print("使用者為:", user.id)

            #取得幫助者的所有訂單
            orders = Order.objects.filter(helper = user.id)

            serializer = OrderSerializer(orders, many=True) 
            return Response({
                "code" : 0,
                "message" : "success",
                "data" : serializer.data 
            }, status=status.HTTP_200_OK)
        except DatabaseError as e:
            return Response({
                'code' : 1,
                'message' : '資料庫錯誤',
                "error" : str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    def post(self, request):
        helper = request.user  # 使用 token 認證拿到登入使用者
        data = request.data #取得前端傳過來的資料
        recipient_id = data.get("recipient_id") #受助者id
        items = data.get("items",[]) #預設為[]

        try:
            recipient = UserInfo.objects.get(id = recipient_id) #確認受助者是否存在
        except UserInfo.DoesNotExist as e:
            return Response({
                "code" : 1,
                "message" : "受助者不存在",
                "error" : str(e)
            }, status = status.status.HTTP_400_BAD_REQUEST)
        
        #若受助者存在，建立訂單
        order = Order.objects.create(helper= helper, recipient = recipient)

        #建立訂單明細
        for item in items:
            product_id = item.get("product_id")
            product_quantity = item.get("product_quantity")

            try :
              product = Product.objects.get(id = product_id) #判斷商品是否存在
              orderdetail = OrderDetail.objects.create(order=order, product=product, quantity = product_quantity)

            except Product.DoesNotExist as e:
              order.delete() #商品不存在，此筆訂單失效
              return Response({
                  "code" : 1,
                  "message" : "商品不存在",
                  "error": str(e)
              })
        

        #成功建立訂單
        serializer = OrderSerializer(order)

        return Response({
            "code" : 0,
            "message" : "success",
            "data":serializer.data,

        }, status=status.HTTP_200_OK)
            



            
            

        


class OrderDetailList(APIView):
    authentication_classes = [TokenAuthentication]   # 啟用 token 認證
    permission_classes = [IsAuthenticated]           # 必須登入才能存取
    def get(self, request, order_id):
        try:
            order = Order.objects.get(id = order_id) #取得訂單

            require_detail = order.get_order_detail.all()

            serializer = OrderDetailSerializer(require_detail, many = True)

            # data = {}
            # data["recipient_info"] = {"recipient_id": recipient.id, "recipient_name":recipient.name}
            # data["recipient_require"] = serializer.data

            return Response({
                "code" : 0,
                "message": "success",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except DatabaseError as e:
            return Response({
                "code" : 1,
                "message" : "資料庫錯誤",
                "error" : str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


