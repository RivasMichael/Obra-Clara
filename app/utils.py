from datetime import date, datetime
from decimal import Decimal, InvalidOperation


def formato_moneda(valor):
    if valor is None:
        return "No registrado"
    try:
        return f"S/ {Decimal(str(valor)):,.2f}"
    except (InvalidOperation, ValueError):
        return "No registrado"


def formato_fecha(valor):
    if not valor:
        return "No registrado"
    if isinstance(valor, datetime):
        valor = valor.date()
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    return "No registrado"


def mostrar(valor):
    return valor if valor not in (None, "") else "No registrado"
