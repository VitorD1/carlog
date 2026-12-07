from rest_framework import serializers

from cars.models import Car
from catalog.models import Operation
from protocols.models import Protocol, ProtocolOperation, ProtocolPart


class OperationSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()

    class Meta:
        model = Operation
        fields = ['id', 'code', 'name', 'category', 'labor_price']


class CarSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField()

    class Meta:
        model = Car
        fields = ['id', 'plate', 'make', 'model', 'year', 'vin', 'mileage', 'owner']


class ProtocolOperationSerializer(serializers.ModelSerializer):
    code = serializers.CharField(source='operation.code')
    name = serializers.CharField(source='operation.name')

    class Meta:
        model = ProtocolOperation
        fields = ['code', 'name', 'labor_price']


class ProtocolPartSerializer(serializers.ModelSerializer):
    total = serializers.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        model = ProtocolPart
        fields = ['name', 'quantity', 'unit_price', 'total']


class ProtocolSerializer(serializers.ModelSerializer):
    car = serializers.StringRelatedField()
    mechanic = serializers.StringRelatedField()
    operations = ProtocolOperationSerializer(source='protocol_operations', many=True)
    parts = ProtocolPartSerializer(many=True)
    labor_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    parts_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    total = serializers.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        model = Protocol
        fields = ['id', 'car', 'mechanic', 'date', 'mileage', 'operations', 'parts', 'labor_total', 'parts_total', 'total', 'notes']
