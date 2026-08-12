from datetime import date
from decimal import Decimal
from app.utils import formato_fecha, formato_moneda
from etl.transformations import clean_number, clean_text, normalize_column

def test_normalizacion_texto(): assert normalize_column("Última Actualización") == "ultima_actualizacion" and clean_text("  una   obra ") == "una obra"
def test_formato_moneda_y_fecha(): assert formato_moneda(1234.5) == "S/ 1,234.50" and formato_fecha(date(2026,8,11)) == "11/08/2026"
def test_validacion_numeros(): assert clean_number("S/ 1,250.50") == Decimal("1250.50") and clean_number("x") is None
