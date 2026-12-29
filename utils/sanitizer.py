
import re
import unicodedata


def sanitize_text(value):
    """
    Normalisasi teks:
    - Normalisasi Unicode
    - Menghapus karakter kontrol
    - Menghapus spasi di awal dan akhir
    - Merapikan spasi berulang
    """

    if not isinstance(value, str):
        return value

    # Normalisasi Unicode
    value = unicodedata.normalize("NFC", value)

    # Menghapus karakter kontrol
    value = re.sub(
        r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]",
        "",
        value
    )

    # Menghapus spasi di awal dan akhir
    value = value.strip()

    # Merapikan spasi berulang
    value = re.sub(r"\s+", " ", value)

    return value


def sanitize_dict(data, excluded_fields=None):
    """
    Sanitasi nilai string dalam dictionary.

    excluded_fields digunakan untuk mengecualikan
    field yang tidak boleh diubah, seperti password.
    """

    if not isinstance(data, dict):
        return data

    if excluded_fields is None:
        excluded_fields = {"password"}

    result = {}

    for key, value in data.items():

        if key in excluded_fields:
            result[key] = value

        elif isinstance(value, str):
            result[key] = sanitize_text(value)

        else:
            result[key] = value

    return result
