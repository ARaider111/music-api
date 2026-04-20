from rest_framework import status
from rest_framework import generics, viewsets, permissions
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from .serializers import RegisterSerializer, ArtistSerializer, ProducerSerializer, ReleaseSerializer, ReviewSerializer, ProductSerializer
from .models import Artist, Producer, Release, Product
from rest_framework.decorators import action

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "user": {
                "username": user.username,
                "email": user.email,
            },
            "message": "User registered successfully"
        })

class ArtistViewSet(viewsets.ModelViewSet):
    queryset = Artist.objects.all()
    serializer_class = ArtistSerializer

    def get_permissions(self):
        # Разрешаем доступ к GET всем пользователям
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # Позволяем доступ без аутентификации
        return super().get_permissions()  # Для других методов используем стандартные проверки

    def retrieve(self, request, *args, **kwargs):
        artist = self.get_object()  # Получаем артиста по ID из URL
        serializer = self.get_serializer(artist)
        return Response(serializer.data)  # Возвращаем данные артиста в формате JSON

    def perform_create(self, serializer):
        # Проверка, является ли пользователь администратором
        if self.request.user.is_staff:
            serializer.save()
        else:
            raise PermissionDenied("You do not have permission to add an artist.")

    def perform_destroy(self, instance):
        # Проверка, является ли пользователь администратором
        if self.request.user.is_staff:
            instance.delete()
        else:
            raise PermissionDenied("You do not have permission to delete this artist.")

class ProducerViewSet(viewsets.ModelViewSet):
    queryset = Producer.objects.all()
    serializer_class = ProducerSerializer

    def get_permissions(self):
        # Разрешаем доступ к GET всем пользователям
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # Позволяем доступ без аутентификации
        return super().get_permissions()  # Для других методов используем стандартные проверки

    def perform_create(self, serializer):
        # Проверка, является ли пользователь администратором
        if self.request.user.is_staff:
            serializer.save()
        else:
            raise PermissionDenied("You do not have permission to add an producer.")

    def retrieve(self, request, *args, **kwargs):
        producer = self.get_object()  # Получаем артиста по ID из URL
        serializer = self.get_serializer(producer)
        return Response(serializer.data)  # Возвращаем данные артиста в формате JSON

    def perform_destroy(self, instance):
        # Проверка, является ли пользователь администратором
        if self.request.user.is_staff:
            instance.delete()
        else:
            raise PermissionDenied("You do not have permission to delete this producer.")

class ReleaseViewSet(viewsets.ModelViewSet):
    queryset = Release.objects.all()
    serializer_class = ReleaseSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # Доступ для всех пользователей
        return [permissions.IsAdminUser()]  # Только администраторы могут добавлять и удалять

    def perform_create(self, serializer):
        if self.request.user.is_staff:
            serializer.save()  # Не нужно передавать id продукта
        else:
            raise PermissionDenied("You do not have permission to add a release.")

    def retrieve(self, request, *args, **kwargs):
        release = self.get_object()  # Получаем артиста по ID из URL
        serializer = self.get_serializer(release)
        return Response(serializer.data)  # Возвращаем данные артиста в формате JSON

    def perform_destroy(self, instance):
        # Проверка, является ли пользователь администратором
        if self.request.user.is_staff:
            instance.delete()
        else:
            raise PermissionDenied("You do not have permission to delete this release.")


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reviews(self, request, pk=None):
        product = self.get_object()  # Получаем продукт по ID из URL
        serializer = ReviewSerializer(data=request.data, context={'request': request})  # Передаем контекст запроса

        if serializer.is_valid():
            review = serializer.save()  # Сохраняем отзыв с текущим пользователем
            product.reviews.add(review)  # Добавляем отзыв к продукту
            return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_permissions(self):
        if self.request.method in ['GET']:
            return [permissions.AllowAny()]  # Доступ для всех пользователей для просмотра продуктов
        elif self.request.method in ['DELETE']:
            return [permissions.IsAdminUser()]  # Только администраторы могут удалять продукты
        else:
            return [permissions.IsAuthenticated()]  # Остальные методы требуют аутентификации

    def retrieve(self, request, *args, **kwargs):
        product = self.get_object()  # Получаем артиста по ID из URL
        serializer = self.get_serializer(product)
        return Response(serializer.data)  # Возвращаем данные артиста в формате JSON

    def destroy(self, request, *args, **kwargs):
        self.get_object().delete()  # Удаляем продукт
        return Response(status=status.HTTP_204_NO_CONTENT)  # Возвращаем статус 204 (No Content)