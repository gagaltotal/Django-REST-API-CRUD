from rest_framework import serializers
from .models import Product
from .validators import validate_file
import bleach

class ProductSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, validators=[validate_file])
    document = serializers.FileField(required=False, validators=[validate_file])

    class Meta:
        model = Product
        fields = '__all__'

    def validate_name(self, value):
        return bleach.clean(value)

    def validate_description(self, value):
        return bleach.clean(value)