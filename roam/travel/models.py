from django.db import models

THEMES = [("sea", "Sea"), ("mountain", "Mountain"), ("beach", "Beach"), ("heritage", "Heritage"), ("paris", "Paris"), ("agra", "Agra")]


class PhotoMixin:
    @property
    def photo_src(self):
        """Uploaded photo first, then pasted link, else empty (the themed illustration shows)."""
        if self.photo:
            return self.photo.url
        return self.image_url


class Destination(PhotoMixin, models.Model):
    name = models.CharField(max_length=80)
    region = models.CharField(max_length=80)
    tagline = models.CharField(max_length=120)
    price_from = models.PositiveIntegerField(help_text="Starting price in PHP")
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.5)
    reviews = models.PositiveIntegerField(default=0)
    theme = models.CharField(max_length=20, choices=THEMES, default="sea",
                             help_text="Gradient used when no photo is uploaded")
    photo = models.ImageField(upload_to="destinations/", blank=True)
    image_url = models.URLField(blank=True, help_text="Optional: paste a link to a photo instead of uploading one")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Package(PhotoMixin, models.Model):
    title = models.CharField(max_length=80)
    blurb = models.CharField(max_length=200)
    theme = models.CharField(max_length=20, choices=THEMES, default="sea")
    photo = models.ImageField(upload_to="packages/", blank=True)
    image_url = models.URLField(blank=True, help_text="Optional: paste a link to a photo instead of uploading one")

    def __str__(self):
        return self.title


class Booking(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    travel_date = models.DateField()
    guests = models.PositiveSmallIntegerField(default=2)
    message = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name} - {self.destination}"
