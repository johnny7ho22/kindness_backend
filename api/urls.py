from django.urls import path #path用來定義URL路由
from .views import Login,StoryList, ProductList, RecipientRequireList, OrderList, OrderDetailList,UserInfoList, Logout

urlpatterns = [
    path('login/', Login.as_view(), name="login"),
    path('logout/', Logout.as_view(), name="logout"),
    path('users/', UserInfoList.as_view(), name="user-list"),
    path('stories/', StoryList.as_view(), name='stories-list'),
    path('products/', ProductList.as_view(), name='products-list'),
    path('users/<int:recipient_id>/requires/', RecipientRequireList.as_view(), name="recipient-require-detail"),
    path('orders/', OrderList.as_view(), name="helper-order-list"),
    path('orders/<int:order_id>/', OrderDetailList.as_view(), name="order-detail"),

]


