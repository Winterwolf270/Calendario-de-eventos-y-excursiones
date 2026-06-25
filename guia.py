import tkinter as tk
import json

def cargar_eventos():
    try:
        with open("eventos.json", "r", encoding="utf-8") as f:
            datos = json.load(f)
        return datos["eventos"]
    except FileNotFoundError:
        return []

def abrir_guia():
    guia = tk.Toplevel()
    guia.title("Guía de Excursiones")
    guia.attributes("-fullscreen", True)

    titulo = tk.Label(guia, text="Guía de Excursiones", font=("Arial", 24, "bold"))
    titulo.pack(pady=20)

    frame = tk.Frame(guia)
    frame.pack(expand=True, fill="both", padx=20, pady=20)

    eventos = cargar_eventos()

    if not eventos:
        lbl = tk.Label(frame, text="No hay eventos disponibles en el catálogo.", font=("Arial", 14))
        lbl.pack(pady=20)
    else:
        for evento in eventos:
            texto = f"{evento['nombre']} | Duración: {evento.get('duracion', evento.get('duracion_horas', 'N/A'))} | Costo: ${evento['costo_por_persona']} por persona"
            btn = tk.Button(frame, text=texto, font=("Arial", 12), width=80, height=2,
                            command=lambda e=evento: mostrar_detalles(e))
            btn.pack(pady=5)

    btn_regresar = tk.Button(guia, text="⬅️ Regresar", font=("Arial", 14), command=guia.destroy)
    btn_regresar.pack(pady=20)

def mostrar_detalles(evento):
    detalles = tk.Toplevel()
    detalles.title(f"Detalles de {evento['nombre']}")
    detalles.geometry("600x500")

    # Duración: puede ser en días o en horas
    if "duracion" in evento:
        duracion_texto = f"{evento['duracion']} día(s)"
    else:
        duracion_texto = f"{evento['duracion_horas']} horas"

    info = f"""
    Excursión: {evento['nombre']}
    Tipo: {evento['tipo']}
    Duración: {duracion_texto}
    Costo por persona: ${evento['costo_por_persona']}
    Horario de recogida: {evento['horario_recogida']}
    Punto de recogida: {evento['punto_recogida']}
    """

    lbl = tk.Label(detalles, text=info, justify="left", font=("Arial", 12))
    lbl.pack(pady=20)

    btn_regresar = tk.Button(detalles, text="⬅️ Regresar", command=detalles.destroy)
    btn_regresar.pack(pady=10)
