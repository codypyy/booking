from django import forms
from django_filters import rest_framework as filters

from booking.models import ServiceOffering


class ServiceOfferingFilterForm(forms.Form):
    def clean(self):
        cleaned_data = super().clean()

        min_price = cleaned_data.get("min_price")
        max_price = cleaned_data.get("max_price")

        if min_price is not None and min_price < 0:
            self.add_error(
                "min_price",
                "Minimum price cannot be negative.",
            )

        if max_price is not None and max_price < 0:
            self.add_error(
                "max_price",
                "Maximum price cannot be negative.",
            )

        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            raise forms.ValidationError(
                "Minimum price cannot exceed maximum price."
            )

        return cleaned_data


class ServiceOfferingFilter(filters.FilterSet):
    provider = filters.NumberFilter(
        field_name="provider_id",
        lookup_expr="exact"
    )

    min_price = filters.NumberFilter(
        field_name="price",
        lookup_expr="gte"
    )

    max_price = filters.NumberFilter(
        field_name="price",
        lookup_expr="lte"
    )

    class Meta:
        model = ServiceOffering
        fields = [
            "provider",
            "min_price",
            "max_price"
        ]
        form = ServiceOfferingFilterForm

