from datetime import datetime, timedelta

CAPACIDAD_DIARIA = 2

def calcular_ocupacion(fecha, reservas):
    """
    Ocupación real de transporte para 'fecha':
    - Cuenta reservas directas del día.
    - Suma 1 por cada reserva del día anterior cuya 'duracion' sea "1 día(s)".
    """
    fecha_str = fecha.strftime("%d/%m/%Y")
    ocupados = sum(1 for r in reservas if r["fecha_ida"] == fecha_str)

    # Arrastre del día anterior si el evento dura 1 día
    dia_anterior = fecha - timedelta(days=1)
    dia_anterior_str = dia_anterior.strftime("%d/%m/%Y")
    for r in reservas:
        if r["fecha_ida"] == dia_anterior_str and "duracion" in r and r["duracion"].startswith("1 día"):
            ocupados += 1

    libres = max(0, CAPACIDAD_DIARIA - ocupados)
    return ocupados, libres
