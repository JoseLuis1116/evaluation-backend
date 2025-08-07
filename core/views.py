from rest_framework import generics, status
from rest_framework.response import Response
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated

class RegisterView(generics.CreateAPIView):
    """
    Permite registrar estudiantes y profesores libremente,
    pero para crear un 'admin' solo un superusuario autenticado.
    """
    serializer_class = RegisterSerializer

    def get_permissions(self):
        role = self.request.data.get('role')
        # Si están intentando crear un admin, exijo ser superusuario
        if role == 'admin':
            return [IsAuthenticated(), IsAdminUser()]
        # Para roles estudiante o profesor permito a cualquiera
        return [AllowAny()]

    def create(self, request, *args, **kwargs):
        role = request.data.get('role')
        # Aseguro que incluso autenticados sin superuser no puedan inyectar rol admin
        if role == 'admin' and not (request.user.is_authenticated and request.user.is_superuser):
            return Response(
                {'detail': 'Solo un superadministrador puede crear un admin.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'role': user.role,
            'username': user.username,
        }, status=status.HTTP_200_OK)

class HomeView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        return Response({
            'message': f'Bienvenido {request.user.username}! Rol: {request.user.get_role_display()}'
        })

class UserView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user