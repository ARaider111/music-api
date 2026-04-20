from django.db import models
from django.contrib.auth.models import User

class Artist(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    birthday = models.DateField()

    def __str__(self):
        return self.name

class Producer(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    birthday = models.DateField()

    def __str__(self):
        return self.name

class Estimation(models.Model):
    rhymes_images = models.IntegerField(null=False)
    structure_rhythm = models.IntegerField(null=False)
    style_implementation = models.IntegerField(null=False)
    personality_charisma = models.IntegerField(null=False)
    atmosphere = models.IntegerField(null=False)

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(rhymes_images__gte=1, rhymes_images__lte=10), name='rhymes_images_range'),
            models.CheckConstraint(check=models.Q(structure_rhythm__gte=1, structure_rhythm__lte=10), name='structure_rhythm_range'),
            models.CheckConstraint(check=models.Q(style_implementation__gte=1, style_implementation__lte=10), name='style_implementation_range'),
            models.CheckConstraint(check=models.Q(personality_charisma__gte=1, personality_charisma__lte=10), name='personality_charisma_range'),
            models.CheckConstraint(check=models.Q(atmosphere__gte=1, atmosphere__lte=10), name='atmosphere_range'),
        ]

class Review(models.Model):
    estimation = models.ForeignKey(Estimation, on_delete=models.CASCADE, null=False)  # Ссылка на таблицу Estimations
    general_assessment = models.IntegerField(null=False)  # Общее значение оценки
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False)  # Ссылка на пользователя

    def save(self, *args, **kwargs):
        # Считаем общее значение оценки при создании объекта Review
        self.general_assessment = (
            self.estimation.rhymes_images +
            self.estimation.structure_rhythm +
            self.estimation.style_implementation +
            self.estimation.personality_charisma +
            self.estimation.atmosphere
        )
        super().save(*args, **kwargs)

class Product(models.Model):
    title = models.CharField(max_length=100, null=False)  # Название релиза
    release_date = models.DateField(null=False)  # Дата релиза
    reviews = models.ManyToManyField(Review, related_name='products')  # Связь с таблицей Reviews

    @property
    def average_rating(self):
        total_reviews = self.reviews.count()
        if total_reviews == 0:
            return 0.0
        total_score = sum(review.general_assessment for review in self.reviews.all())
        return total_score / total_reviews

class Release(models.Model):
    artists = models.ManyToManyField(Artist, related_name='releases')  # Связь с таблицей Artists (многие ко многим)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=False)  # Ссылка на таблицу Products
    producers = models.ManyToManyField(Producer, related_name='releases')  # Связь с таблицей Producers (многие ко многим)

    @property
    def average_score(self):
        # Вычисляем среднюю оценку всех оценок продукта
        total_score = sum(review.general_assessment for review in self.product.reviews.all())
        count_reviews = self.product.reviews.count()
        return total_score / count_reviews if count_reviews > 0 else 0.0