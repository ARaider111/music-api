from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Artist, Producer, Release, Product, Estimation, Review


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('username', 'email', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user

class ArtistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artist
        fields = '__all__'

class ProducerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producer
        fields = '__all__'

class EstimationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estimation
        fields = ['rhymes_images', 'structure_rhythm', 'style_implementation', 'personality_charisma', 'atmosphere']

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']  # Укажите необходимые поля

class ReviewSerializer(serializers.ModelSerializer):
    estimation = EstimationSerializer()  # Вложенный сериализатор для критериев
    user = UserSerializer(read_only=True)  # Вложенный сериализатор для пользователя
    general_assessment = serializers.FloatField(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'estimation', 'general_assessment', 'user']  # Включаем пользователя

    def create(self, validated_data):
        estimation_data = validated_data.pop('estimation')  # Извлекаем данные о критериях
        estimation_instance = Estimation.objects.create(**estimation_data)  # Создаем экземпляр Estimation

        review_instance = Review.objects.create(
            **validated_data,
            estimation=estimation_instance,
            user=self.context['request'].user  # Устанавливаем текущего пользователя как автора отзыва
        )
        return review_instance


class ProductSerializer(serializers.ModelSerializer):
    average_rating = serializers.FloatField(read_only=True)  # Средняя оценка продукта (только для чтения)
    reviews = ReviewSerializer(many=True, read_only=True)  # Вложенные отзывы (только для чтения)

    class Meta:
        model = Product
        fields = ['id', 'title', 'release_date', 'average_rating', 'reviews']

class ProductBasicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'title', 'release_date']  # Указываем только id, название и дату релиза

class ReleaseSerializer(serializers.ModelSerializer):
    product = ProductBasicSerializer() # Указываем только ID продукта
    artists = serializers.PrimaryKeyRelatedField(queryset=Artist.objects.all(), many=True)  # Для записи
    producers = serializers.PrimaryKeyRelatedField(queryset=Producer.objects.all(), many=True)  # Для записи

    class Meta:
        model = Release
        fields = ['id', 'product', 'artists', 'producers']  # Убедитесь, что здесь нет average_rating и reviews

    def create(self, validated_data):
        product_data = validated_data.pop('product')
        product = Product.objects.create(**product_data)
        release = Release.objects.create(product=product)

        artists = validated_data.pop('artists', [])
        producers = validated_data.pop('producers', [])

        release.artists.set(artists)
        release.producers.set(producers)

        return release

    def to_representation(self, instance):
        """Переопределяем метод для отображения полной информации об артистах и продюсерах при чтении"""
        representation = super().to_representation(instance)
        representation['artists'] = ArtistSerializer(instance.artists.all(), many=True).data
        representation['producers'] = ProducerSerializer(instance.producers.all(), many=True).data
        return representation



