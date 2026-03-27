def parse_payload(request, required_fields: list[str] | None = None) -> dict:
    """Read JSON or form data and validate required values."""

    data = request.get_json(silent=True)
    if not data:
        data = request.form.to_dict()

    errors = []
    required_fields = required_fields or []

    for field in required_fields:
        value = data.get(field) if isinstance(data, dict) else None
        if value is None or str(value).strip() == "":
            errors.append(f"{field} is required.")

    return {"data": data or {}, "errors": errors}


def split_symptoms(value) -> list[str]:
    """Normalize symptom input from a string or list."""

    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [item.strip() for item in str(value).split(",") if item.strip()]


def coerce_float(value, default: float | None = None) -> float | None:
    """Convert an incoming value to float when possible."""

    if value in (None, ""):
        return default

    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def coerce_int(value, default: int | None = None) -> int | None:
    """Convert an incoming value to int when possible."""

    if value in (None, ""):
        return default

    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def safe_lower(value: str | None) -> str:
    """Lowercase optional text safely."""

    return str(value or "").strip().lower()
