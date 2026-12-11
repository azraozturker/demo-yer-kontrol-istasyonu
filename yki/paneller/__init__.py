"""paneller: Ana penceredeki her bölüm ayrı bir dosyada, ayrı bir sınıf."""


def yeniden_boya(widget):
    """setProperty ile değişen özelliğin QSS'e yansıması için stili yeniden hesaplatır."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)