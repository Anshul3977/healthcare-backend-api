"""Small environment parsing helpers that do not depend on Django."""


def as_bool(value, default=False):
    """Parse a string environment value into a boolean.

    Accepts the common spellings Render and local shells use. An empty value
    falls back to ``default`` so an unset variable and a blank one behave alike.
    """
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text == '':
        return default
    if text in {'1', 'true', 'yes', 'on'}:
        return True
    if text in {'0', 'false', 'no', 'off'}:
        return False
    return default


def csv_list(value):
    """Split a comma-separated setting into a list of non-empty items."""
    if not value:
        return []
    return [item.strip() for item in str(value).split(',') if item.strip()]
