
from datetime import timedelta

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

from .models import (
    FarmProfile,
    FieldPlot,
    SensorReading,
    AnomalyEvent,
)


def login_view(request):
    error = None

    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )

        if user:
            login(request, user)
            return redirect("dashboard")

        error = "Identifiants incorrects."

    return render(request, "agriculture/login.html", {"error": error})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard(request):
    farms = (
        FarmProfile.objects.all()
        if request.user.is_staff
        else FarmProfile.objects.filter(owner=request.user)
    )

    plots = FieldPlot.objects.filter(
        farm__in=farms
    ).select_related("farm")

    for plot in plots:
        plot.latest_moisture = plot.readings.filter(
            sensor_type="moisture"
        ).first()

        plot.latest_temperature = plot.readings.filter(
            sensor_type="temperature"
        ).first()

        plot.latest_humidity = plot.readings.filter(
            sensor_type="humidity"
        ).first()

    anomalies_queryset = AnomalyEvent.objects.filter(
        plot__in=plots
    ).select_related("plot")

    anomalies = anomalies_queryset.order_by("-timestamp")[:8]

    total_readings = SensorReading.objects.filter(
        plot__in=plots
    ).count()

    total_anomalies = anomalies_queryset.count()

    unresolved_anomalies = anomalies_queryset.filter(
        is_resolved=False
    ).count()

    context = {
        "farms": farms,
        "plots": plots,
        "anomalies": anomalies,
        "total_readings": total_readings,
        "total_anomalies": total_anomalies,
        "unresolved_anomalies": unresolved_anomalies,
    }

    return render(request, "agriculture/dashboard.html", context)


@login_required
def plot_detail(request, plot_id):
    plots = FieldPlot.objects.select_related("farm")

    if not request.user.is_staff:
        plots = plots.filter(farm__owner=request.user)

    plot = get_object_or_404(plots, pk=plot_id)

    readings = list(
        plot.readings.order_by("-timestamp")[:90]
    )

    readings.reverse()

    anomalies = plot.anomalies.all()[:15]

    labels = [
        reading.timestamp.strftime("%d/%m %H:%M")
        for reading in readings
    ]

    series = {
        kind: [
            reading.value if reading.sensor_type == kind else None
            for reading in readings
        ]
        for kind in ["moisture", "temperature", "humidity"]
    }

    context = {
        "plot": plot,
        "anomalies": anomalies,
        "labels": labels,
        "series": series,
    }

    return render(request, "agriculture/plot_detail.html", context)


@login_required
def alerts_page(request):
    plots = (
        FieldPlot.objects.all()
        if request.user.is_staff
        else FieldPlot.objects.filter(farm__owner=request.user)
    )

    base_queryset = AnomalyEvent.objects.filter(
        plot__in=plots
    )

    anomalies = (
        base_queryset
        .select_related("plot", "recommendation")
        .order_by("-timestamp")[:100]
    )

    # Indicateurs généraux calculés sur toutes les alertes
    total_alerts = base_queryset.count()
    critical_alerts = base_queryset.filter(
        severity="critical"
    ).count()
    unresolved_alerts = base_queryset.filter(
        is_resolved=False
    ).count()
    resolved_alerts = base_queryset.filter(
        is_resolved=True
    ).count()

    # Répartition par gravité
    severity_counts = {
        item["severity"]: item["total"]
        for item in base_queryset.values("severity").annotate(
            total=Count("id")
        )
    }

    severity_labels = [
        "Critiques",
        "Élevées",
        "Moyennes",
        "Faibles",
    ]

    severity_values = [
        severity_counts.get("critical", 0),
        severity_counts.get("high", 0),
        severity_counts.get("medium", 0),
        severity_counts.get("low", 0),
    ]

    # Répartition par type de capteur
    sensor_counts = {
        item["sensor_type"]: item["total"]
        for item in base_queryset.values("sensor_type").annotate(
            total=Count("id")
        )
    }

    sensor_labels = [
        "Humidité du sol",
        "Température",
        "Humidité ambiante",
    ]

    sensor_values = [
        sensor_counts.get("moisture", 0),
        sensor_counts.get("temperature", 0),
        sensor_counts.get("humidity", 0),
    ]

    # Évolution quotidienne des alertes sur les 7 derniers jours
    today = timezone.localdate()
    first_day = today - timedelta(days=6)

    daily_queryset = (
        base_queryset
        .filter(timestamp__date__gte=first_day)
        .annotate(day=TruncDate("timestamp"))
        .values("day")
        .annotate(total=Count("id"))
        .order_by("day")
    )

    daily_counts = {
        item["day"]: item["total"]
        for item in daily_queryset
    }

    daily_labels = []
    daily_values = []

    for offset in range(7):
        day = first_day + timedelta(days=offset)
        daily_labels.append(day.strftime("%d/%m"))
        daily_values.append(daily_counts.get(day, 0))

    chart_data = {
        "severity_labels": severity_labels,
        "severity_values": severity_values,
        "sensor_labels": sensor_labels,
        "sensor_values": sensor_values,
        "daily_labels": daily_labels,
        "daily_values": daily_values,
    }

    context = {
        "anomalies": anomalies,
        "total_alerts": total_alerts,
        "critical_alerts": critical_alerts,
        "unresolved_alerts": unresolved_alerts,
        "resolved_alerts": resolved_alerts,
        "chart_data": chart_data,
    }

    return render(request, "agriculture/alerts.html", context)
