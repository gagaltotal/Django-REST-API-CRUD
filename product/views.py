from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Product
from .serializers import ProductSerializer
from django.shortcuts import get_object_or_404

# LIST & CREATE
class ProductListCreateAPIView(APIView):

    def get(self, request):
        products = Product.objects.all().order_by('-id')

        # pagination
        page = int(request.GET.get('page', 1))
        per_page = 5
        start = (page - 1) * per_page
        end = start + per_page

        serializer = ProductSerializer(products[start:end], many=True)

        return Response({
            "page": page,
            "total": products.count(),
            "results": serializer.data
        })

    def post(self, request):
        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# DETAIL, UPDATE, DELETE
class ProductDetailAPIView(APIView):

    def get_object(self, pk):
        return get_object_or_404(Product, pk=pk)

    def get(self, request, pk):
        product = self.get_object(pk)
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    def put(self, request, pk):
        product = self.get_object(pk)
        serializer = ProductSerializer(product, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        product = self.get_object(pk)
        product.delete()
        return Response({"message": "Deleted"}, status=status.HTTP_204_NO_CONTENT)
