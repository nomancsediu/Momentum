from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import UserProfile
from rest_framework import serializers

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Check if user is approved
        profile, created = UserProfile.objects.get_or_create(user=self.user)
        if not profile.is_approved:
            raise serializers.ValidationError('Your account is pending approval. Please contact admin.')
        
        # Add custom claims
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
        }
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def login_api(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({
            'error': 'Username and password required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(username=username, password=password)
    
    if user:
        profile, created = UserProfile.objects.get_or_create(user=user)
        if not profile.is_approved:
            return Response({
                'error': 'Your account is pending approval. Please contact admin.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
            }
        })
    
    return Response({
        'error': 'Invalid credentials'
    }, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
@permission_classes([AllowAny])
def register_api(request):
    first_name = request.data.get('first_name')
    last_name = request.data.get('last_name')
    email = request.data.get('email')
    password1 = request.data.get('password1')
    password2 = request.data.get('password2')
    
    if not all([first_name, last_name, email, password1, password2]):
        return Response({
            'error': 'All fields are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if password1 != password2:
        return Response({
            'error': 'Passwords do not match'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(username=email).exists():
        return Response({
            'error': 'User with this email already exists'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = User.objects.create_user(
        username=email,
        email=email,
        password=password1,
        first_name=first_name,
        last_name=last_name
    )
    UserProfile.objects.get_or_create(user=user)
    
    return Response({
        'message': 'User created successfully'
    }, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile_api(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    return Response({
        'user': {
            'id': request.user.id,
            'username': request.user.username,
            'email': request.user.email,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        },
        'profile': {
            'bio': profile.bio,
            'learning_streak': profile.learning_streak,
            'can_access_ml': profile.can_access_ml,
            'can_access_leetcode': profile.can_access_leetcode,
            'can_access_development': profile.can_access_development,
            'is_approved': profile.is_approved,
        }
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_api(request):
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        return Response({'message': 'Successfully logged out'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            profile, created = UserProfile.objects.get_or_create(user=user)
            if profile.is_approved:
                auth_login(request, user)
                request.session['fresh_login'] = True
                return redirect('dashboard')
            else:
                return render(request, 'registration/login.html', {
                    'error': 'Your account is pending approval. Please contact admin.'
                })
        else:
            return render(request, 'registration/login.html', {
                'error': 'Invalid email or password.'
            })
    
    return render(request, 'registration/login.html')

def register_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 == password2:
            if User.objects.filter(username=email).exists():
                return render(request, 'registration/register.html', {
                    'error': 'User with this email already exists.'
                })
            
            username = email
            user = User.objects.create_user(
                username=username, 
                email=email, 
                password=password1, 
                first_name=first_name, 
                last_name=last_name
            )
            UserProfile.objects.get_or_create(user=user)
            return redirect('login')
        else:
            return render(request, 'registration/register.html', {
                'error': 'Passwords do not match.'
            })
    
    return render(request, 'registration/register.html')