"""Единообразное тело HTTP-ошибки."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ErrorResponse:
    """Машиночитаемый код и понятное человеку объяснение на русском языке."""

    code: str
    message: str

    def to_dict(self) -> dict[str, dict[str, str]]:
        """Сформировать словарь, который Flask преобразует в JSON."""
        return {"error": {"code": self.code, "message": self.message}}
