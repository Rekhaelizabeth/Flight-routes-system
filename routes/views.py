from __future__ import annotations

from typing import Dict, Optional

from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import (
    AirportForm,
    NthNodeSearchForm,
    RouteForm,
    ShortestRouteForm,
)
from .models import Airport, Route


def _network_snapshot() -> Dict[str, object]:
    airport_count = Airport.objects.count()
    route_count = Route.objects.count()

    origin_route_counts = (
        Route.objects.values("origin")
        .annotate(position_total=Count("position", distinct=True))
    )
    balanced_origins = origin_route_counts.filter(position_total=2).count()
    origin_count = origin_route_counts.count()

    balanced_percentage = 0
    if origin_count:
        balanced_percentage = round((balanced_origins / origin_count) * 100, 1)

    longest_route = (
        Route.objects.select_related("origin", "destination").order_by("-duration").first()
    )
    fastest_route = (
        Route.objects.select_related("origin", "destination").order_by("duration").first()
    )

    return {
        "airport_count": airport_count,
        "route_count": route_count,
        "balanced_routes_count": balanced_origins,
        "balanced_routes_percentage": balanced_percentage,
        "longest_route": longest_route,
        "fastest_route": fastest_route,
    }


def landing(request: HttpRequest) -> HttpResponse:
    context = _network_snapshot()
    return render(request, "routes/landing.html", context)


def dashboard(request: HttpRequest) -> HttpResponse:
    airport_form = AirportForm(prefix="airport")
    route_form = RouteForm(prefix="route")
    nth_form = NthNodeSearchForm(prefix="nth")
    shortest_form = ShortestRouteForm(prefix="shortest")

    nth_result: Optional[Dict] = None
    shortest_result: Optional[Dict] = None

    stats = _network_snapshot()

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create_airport":
            airport_form = AirportForm(request.POST, prefix="airport")
            if airport_form.is_valid():
                airport_form.save()
                messages.success(request, "Airport created successfully.")
                return redirect(reverse("routes:dashboard"))
        elif action == "create_route":
            route_form = RouteForm(request.POST, prefix="route")
            if route_form.is_valid():
                route_form.save()
                messages.success(request, "Route created successfully.")
                return redirect(reverse("routes:dashboard"))
        elif action == "search_nth":
            nth_form = NthNodeSearchForm(request.POST, prefix="nth")
            if nth_form.is_valid():
                start_airport = nth_form.cleaned_data["start_airport"]
                direction = nth_form.cleaned_data["direction"]
                steps = nth_form.cleaned_data["steps"]

                current = start_airport
                traversed: list[Route] = []

                for idx in range(steps):
                    next_route = (
                        Route.objects.select_related("destination")
                        .filter(origin=current, position=direction)
                        .first()
                    )
                    if not next_route:
                        nth_result = {
                            "found": False,
                            "missing_after": idx,
                            "direction": direction,
                            "path": traversed,
                            "start": start_airport,
                            "requested_steps": steps,
                        }
                        break
                    traversed.append(next_route)
                    current = next_route.destination
                else:
                    nth_result = {
                        "found": True,
                        "direction": direction,
                        "path": traversed,
                        "start": start_airport,
                        "target": current,
                        "requested_steps": steps,
                    }
        elif action == "search_shortest":
            shortest_form = ShortestRouteForm(request.POST, prefix="shortest")
            if shortest_form.is_valid():
                origin = shortest_form.cleaned_data["origin"]
                destination = shortest_form.cleaned_data["destination"]

                shortest_route = (
                    Route.objects.select_related("origin", "destination")
                    .filter(
                        Q(origin=origin, destination=destination)
                        | Q(origin=destination, destination=origin)
                    )
                    .order_by("duration")
                    .first()
                )

                shortest_result = {
                    "origin": origin,
                    "destination": destination,
                    "route": shortest_route,
                }

    context = {
        "airport_form": airport_form,
        "route_form": route_form,
        "nth_form": nth_form,
        "shortest_form": shortest_form,
        "nth_result": nth_result,
        "shortest_result": shortest_result,
        **stats,
    }
    return render(request, "routes/dashboard.html", context)
