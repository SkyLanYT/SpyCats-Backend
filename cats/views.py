from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from .models import SpyCat, Mission, Target
from .serializers import (
    SpyCatSerializer, SpyCatSalarySerializer,
    MissionCreateSerializer, MissionSerializer,
    TargetSerializer, TargetUpdateSerializer
)


class HealthView(APIView):
    def get(self, request):
        return Response({"status": "ok", "service": "Spy Cat Agency API"})


class SpyCatViewSet(viewsets.ModelViewSet):
    queryset = SpyCat.objects.all().order_by("id")
    serializer_class = SpyCatSerializer

    # allow only salary updates via PATCH
    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = SpyCatSalarySerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SpyCatSerializer(instance).data, status=status.HTTP_200_OK)


class MissionViewSet(viewsets.GenericViewSet):
    queryset = Mission.objects.all().order_by("-created_at")

    @extend_schema(
        responses=MissionSerializer(many=True)
    )
    def list(self, request):
        return Response(MissionSerializer(self.get_queryset(), many=True).data)

    @extend_schema(
        responses=MissionSerializer
    )
    def retrieve(self, request, pk=None):
        mission = get_object_or_404(self.get_queryset(), pk=pk)
        return Response(MissionSerializer(mission).data)

    @extend_schema(
        request=MissionCreateSerializer,
        responses=MissionSerializer
    )
    def create(self, request):
        ser = MissionCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        mission = ser.save()
        return Response(MissionSerializer(mission).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        responses=None
    )
    def destroy(self, request, pk=None):
        mission = get_object_or_404(Mission, pk=pk)
        if mission.assigned_cat_id:
            return Response({"detail": "Cannot delete assigned mission."}, status=409)
        mission.delete()
        return Response(status=204)

    @extend_schema(
        request={"application/json": {"type": "object", "properties": {"cat_id": {"type": "integer"}}, "required": ["cat_id"]}},
        responses=MissionSerializer
    )
    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        mission = get_object_or_404(Mission, pk=pk)
        if mission.is_completed:
            return Response({"detail": "Mission is completed."}, status=409)
        cat_id = request.data.get("cat_id")
        if not cat_id:
            return Response({"detail": "cat_id is required."}, status=400)
        cat = get_object_or_404(SpyCat, pk=cat_id)
        if getattr(cat, "assigned_mission_id", None):
            return Response({"detail": "Cat already has an assigned mission."}, status=409)
        mission.assigned_cat = cat
        mission.save(update_fields=["assigned_cat"])
        return Response(MissionSerializer(mission).data, status=200)


class TargetViewSet(viewsets.GenericViewSet):
    queryset = Target.objects.select_related("mission").all()

    @extend_schema(responses=TargetSerializer)
    def retrieve(self, request, pk=None, mission_pk=None):
        target = get_object_or_404(self.queryset.filter(mission_id=mission_pk), pk=pk)
        return Response(TargetSerializer(target).data)

    @extend_schema(request=TargetUpdateSerializer, responses=TargetSerializer)
    def partial_update(self, request, pk=None, mission_pk=None):
        target = get_object_or_404(self.queryset.filter(mission_id=mission_pk), pk=pk)
        ser = TargetUpdateSerializer(instance=target, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(TargetSerializer(target).data)