from django import forms

from .models import Airport, Route


class AirportForm(forms.ModelForm):
    class Meta:
        model = Airport
        fields = ["code", "name"]
        widgets = {
            "code": forms.TextInput(attrs={"placeholder": "e.g. JFK"}),
            "name": forms.TextInput(attrs={"placeholder": "Optional name"}),
        }


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ["origin", "destination", "position", "duration"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        airport_qs = Airport.objects.order_by("code")
        self.fields["origin"].queryset = airport_qs
        self.fields["destination"].queryset = airport_qs

    def clean(self):
        cleaned_data = super().clean()
        origin = cleaned_data.get("origin")
        destination = cleaned_data.get("destination")
        position = cleaned_data.get("position")

        if origin and destination and origin == destination:
            raise forms.ValidationError(
                "Origin and destination must refer to different airports."
            )
        if origin and position:
            existing = Route.objects.filter(origin=origin, position=position)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            dup_exists = existing.exists()
            if dup_exists:
                self.add_error(
                    "position",
                    f"{origin} already has a {dict(Route.PositionChoices.choices)[position]} route.",
                )
        return cleaned_data


class NthNodeSearchForm(forms.Form):
    start_airport = forms.ModelChoiceField(
        queryset=Airport.objects.none(),
        label="Starting airport",
    )
    direction = forms.ChoiceField(
        choices=Route.PositionChoices.choices,
        label="Direction",
    )
    steps = forms.IntegerField(
        min_value=1,
        label="Steps",
        help_text="How many levels to traverse from the starting airport.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["start_airport"].queryset = Airport.objects.order_by("code")


class ShortestRouteForm(forms.Form):
    origin = forms.ModelChoiceField(
        queryset=Airport.objects.none(),
        label="Origin airport",
    )
    destination = forms.ModelChoiceField(
        queryset=Airport.objects.none(),
        label="Destination airport",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        airport_qs = Airport.objects.order_by("code")
        self.fields["origin"].queryset = airport_qs
        self.fields["destination"].queryset = airport_qs

    def clean(self):
        cleaned_data = super().clean()
        origin = cleaned_data.get("origin")
        destination = cleaned_data.get("destination")

        if origin and destination and origin == destination:
            raise forms.ValidationError(
                "Select two different airports to compare routes."
            )
        return cleaned_data
