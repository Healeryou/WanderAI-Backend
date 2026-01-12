from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User
import bcrypt

class RegisterView(APIView):
    """用户注册视图"""
    def post(self, request):
        data = request.data
        
        # 验证必填字段
        required_fields = ['name', 'email', 'password']
        if not all(field in data for field in required_fields):
            return Response(
                {"success": False, "error": {"message": "缺少必要参数"}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 检查邮箱是否已注册
        if User.objects.filter(email=data['email']).exists():
            return Response(
                {"success": False, "error": {"message": "邮箱已被注册"}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 加密密码
        password_hash = bcrypt.hashpw(
            data['password'].encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        # 创建用户
        user = User.objects.create(
            name=data['name'],
            email=data['email'],
            password_hash=password_hash
        )
        
        # 生成JWT令牌
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "success": True,
            "user": {
                "userId": user.user_id,
                "name": user.name,
                "email": user.email
            },
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }
        }, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    """用户登录视图"""
    def post(self, request):
        data = request.data
        
        # 验证必填字段
        required_fields = ['email', 'password']
        if not all(field in data for field in required_fields):
            return Response(
                {"success": False, "error": {"message": "缺少必要参数"}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 查找用户
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "邮箱或密码错误"}},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # 验证密码
        if not bcrypt.checkpw(
            data['password'].encode('utf-8'), 
            user.password_hash.encode('utf-8')
        ):
            return Response(
                {"success": False, "error": {"message": "邮箱或密码错误"}},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # 生成JWT令牌
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "success": True,
            "user": {
                "userId": user.user_id,
                "name": user.name,
                "email": user.email,
                "savedTripsCount": user.saved_trips_count
            },
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }
        })

class LogoutView(APIView):
    """用户登出视图"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # 使刷新令牌失效
            refresh_token = request.data["refresh_token"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"success": True, "message": "成功登出"})
        except Exception as e:
            return Response(
                {"success": False, "error": {"message": "登出失败"}},
                status=status.HTTP_400_BAD_REQUEST
            )

class UserProfileView(APIView):
    """用户资料视图"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # 返回当前认证用户的资料
        user = request.user
        return Response({
            "success": True,
            "user": {
                "userId": user.user_id,
                "name": user.name,
                "email": user.email,
                "savedTripsCount": user.saved_trips_count,
                "createdAt": user.created_at.isoformat()
            }
        })
    
    def put(self, request):
        # 更新用户资料
        user = request.user
        data = request.data
        
        # 更新可选字段
        if 'name' in data:
            user.name = data['name']
        
        user.save()
        
        return Response({
            "success": True,
            "user": {
                "userId": user.user_id,
                "name": user.name,
                "email": user.email,
                "savedTripsCount": user.saved_trips_count
            }
        })