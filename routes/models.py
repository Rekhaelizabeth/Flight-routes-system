from django.db import models
from django.utils.translation import gettext_lazy as _


class Airport(models.Model):
    code = models.CharField(
        max_length=10,
        unique=True,
        help_text=_("Unique airport code, e.g. 'DEL' or 'JFK'."),
    )
    name = models.CharField(
        max_length=100,
        blank=True,
        help_text=_("Optional human-readable airport name."),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} ({self.name})" if self.name else self.code


class Route(models.Model):
    class PositionChoices(models.TextChoices):
        LEFT = "left", _("Left")
        RIGHT = "right", _("Right")

    origin = models.ForeignKey(
        Airport,
        on_delete=models.CASCADE,
        related_name="outbound_routes",
        help_text=_("Parent airport for the route."),
    )
    destination = models.ForeignKey(
        Airport,
        on_delete=models.CASCADE,
        related_name="inbound_routes",
        help_text=_("Child airport for the route."),
    )
    position = models.CharField(
        max_length=5,
        choices=PositionChoices.choices,
        help_text=_("Relative position of the destination from the origin."),
    )
    duration = models.PositiveIntegerField(
        help_text=_("Duration in minutes (or distance units) for this route."),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["origin__code", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["origin", "position"],
                name="unique_route_per_position",
            ),
            models.CheckConstraint(
                check=~models.Q(origin=models.F("destination")),
                name="route_origin_not_destination",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.origin} -> {self.destination} ({self.get_position_display()})"
