"""Server-side validation for EcoTrack forms.

Returns ``(cleaned_data, errors)`` where ``errors`` maps a form field name to
a friendly message. HTML validation is a convenience only; this module is the
authority so the database never receives bad data.
"""

import re
from datetime import date, datetime

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _text(form, field, label, errors, min_len=1, max_len=200):
    """Read, trim and length-check a text field."""
    value = (form.get(field) or "").strip()
    if not value:
        errors[field] = f"{label} is required."
    elif len(value) < min_len:
        errors[field] = f"{label} must be at least {min_len} characters."
    elif len(value) > max_len:
        errors[field] = f"{label} must be {max_len} characters or fewer."
    return value


def validate_registration(form, valid_category_ids):
    """Validate the 'Register E-Waste' form."""
    errors = {}
    data = {}

    data["name"] = _text(form, "name", "Your name", errors, 2, 80)
    email = _text(form, "email", "Email address", errors, 5, 120)
    if email and "email" not in errors and not EMAIL_RE.match(email):
        errors["email"] = "Enter a valid email, for example name@example.com."
    data["email"] = email.lower()

    data["device_name"] = _text(form, "device_name", "Device name", errors, 2, 80)
    data["pickup_location"] = _text(
        form, "pickup_location", "Pickup location", errors, 5, 200
    )

    description = (form.get("description") or "").strip()
    if len(description) > 400:
        errors["description"] = "Description must be 400 characters or fewer."
    data["description"] = description

    raw_category = (form.get("category_id") or "").strip()
    data["category_id"] = None
    if not raw_category:
        errors["category_id"] = "Choose an e-waste category."
    elif not raw_category.isdigit() or int(raw_category) not in valid_category_ids:
        errors["category_id"] = "Choose a category from the list."
    else:
        data["category_id"] = int(raw_category)

    raw_quantity = (form.get("quantity") or "").strip()
    data["quantity"] = None
    if not raw_quantity:
        errors["quantity"] = "Quantity is required."
    elif not raw_quantity.isdigit():
        errors["quantity"] = "Quantity must be a whole number."
    elif not 1 <= int(raw_quantity) <= 100:
        errors["quantity"] = "Quantity must be between 1 and 100."
    else:
        data["quantity"] = int(raw_quantity)

    return data, errors


def validate_pickup(form, registration_ids, centre_ids):
    """Validate the 'Request Pickup' form."""
    errors = {}
    data = {}

    raw_registration = (form.get("registration_id") or "").strip()
    data["registration_id"] = None
    if (
        not raw_registration
        or not raw_registration.isdigit()
        or int(raw_registration) not in registration_ids
    ):
        errors["registration_id"] = "Select one of your registered e-waste entries."
    else:
        data["registration_id"] = int(raw_registration)

    raw_centre = (form.get("centre_id") or "").strip()
    data["centre_id"] = None
    if raw_centre:
        if not raw_centre.isdigit() or int(raw_centre) not in centre_ids:
            errors["centre_id"] = "Choose a collection centre from the list."
        else:
            data["centre_id"] = int(raw_centre)

    raw_date = (form.get("preferred_date") or "").strip()
    data["preferred_date"] = raw_date or None
    if raw_date:
        try:
            chosen = datetime.strptime(raw_date, "%Y-%m-%d").date()
        except ValueError:
            errors["preferred_date"] = "Use a valid date in YYYY-MM-DD format."
        else:
            if chosen < date.today():
                errors["preferred_date"] = "The preferred date cannot be in the past."

    notes = (form.get("notes") or "").strip()
    if len(notes) > 300:
        errors["notes"] = "Notes must be 300 characters or fewer."
    data["notes"] = notes

    return data, errors
