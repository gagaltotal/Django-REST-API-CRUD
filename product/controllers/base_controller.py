"""
MVC **Controller** layer — generic OOP base classes.

These classes own the request/response handling (the "C" in MVC).
They are intentionally generic so a new resource only needs to declare
its `model` and `serializer_class`.

Nothing about the feature behaviour changes here: the list/pagination,
create, detail, update and delete logic is exactly the same as before,
just extracted into reusable, inheritable classes.
"""
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


class BaseController(APIView):
    """Base class shared by every REST controller."""

    #: Django model handled by the controller.
    model = None
    #: DRF serializer used to (de)serialize the model.
    serializer_class = None

    def get_queryset(self):
        """Return the base queryset for this controller."""
        if self.model is None:
            raise NotImplementedError("Controller must define a `model`.")
        return self.model.objects.all()

    def get_object(self, pk):
        """Return a single object or raise HTTP 404."""
        return get_object_or_404(self.get_queryset(), pk=pk)


class ListCreateController(BaseController):
    """Controller for collection endpoints: ``GET`` (list) and ``POST`` (create)."""

    #: Number of items returned per page (manual pagination).
    paginate_by = 5
    #: Default ordering applied to the collection.
    ordering = ("-id",)

    def get_queryset(self):
        return super().get_queryset().order_by(*self.ordering)

    def paginate(self, request, queryset):
        """
        Manual pagination.

        Kept byte-for-byte compatible with the original implementation:
        ``?page=N`` selects a slice of ``paginate_by`` items.
        """
        page = int(request.GET.get("page", 1))
        per_page = self.paginate_by
        start = (page - 1) * per_page
        end = start + per_page
        return page, queryset[start:end]

    def get(self, request):
        queryset = self.get_queryset()
        page, page_items = self.paginate(request, queryset)
        serializer = self.serializer_class(page_items, many=True)
        return Response({
            "page": page,
            "total": queryset.count(),
            "results": serializer.data,
        })

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DetailController(BaseController):
    """Controller for single-resource endpoints: ``GET`` / ``PUT`` / ``DELETE``."""

    def get(self, request, pk):
        obj = self.get_object(pk)
        serializer = self.serializer_class(obj)
        return Response(serializer.data)

    def put(self, request, pk):
        obj = self.get_object(pk)
        serializer = self.serializer_class(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        obj = self.get_object(pk)
        obj.delete()
        return Response({"message": "Deleted"}, status=status.HTTP_204_NO_CONTENT)
