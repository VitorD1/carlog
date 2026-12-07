from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated

from api.permissions import IsOwner
from api.serializers import OperationSerializer, CarSerializer, ProtocolSerializer
from cars.models import Car
from catalog.models import Operation
from common.mixins import is_mechanic
from protocols.models import Protocol


class OperationListApiView(ListAPIView):
    queryset = Operation.objects.select_related('category')
    serializer_class = OperationSerializer
    permission_classes = [AllowAny]


class CarListApiView(ListCreateAPIView):
    serializer_class = CarSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Car.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class CarDetailApiView(RetrieveUpdateDestroyAPIView):
    queryset = Car.objects.all()
    serializer_class = CarSerializer
    permission_classes = [IsAuthenticated, IsOwner]


class ProtocolListApiView(ListAPIView):
    serializer_class = ProtocolSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if is_mechanic(self.request.user):
            return Protocol.objects.filter(mechanic=self.request.user)
        return Protocol.objects.filter(car__owner=self.request.user)


class ProtocolDetailApiView(RetrieveAPIView):
    serializer_class = ProtocolSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if is_mechanic(self.request.user):
            return Protocol.objects.all()
        return Protocol.objects.filter(car__owner=self.request.user)
