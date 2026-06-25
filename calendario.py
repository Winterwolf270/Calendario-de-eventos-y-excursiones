import tkinter as tk
import calendar
from datetime import datetime
import json
from tkinter import messagebox
from logica import calcular_ocupacion

# Diccionario de eventos en memoria
eventos = {}

def cargar_reservas():
    hoy = datetime.now().date()
    eventos.clear()

    try:
        with open("reservas.json", "r", encoding="utf-8") as f:
            datos = json.load(f)
    except FileNotFoundError:
        datos = {"reservas": []}

    reservas_validas = []
    for r in datos["reservas"]:
        fecha_ida = datetime.strptime(r["fecha_ida"], "%d/%m/%Y").date()
        if fecha_ida >= hoy:
            reservas_validas.append(r)
            clave = (fecha_ida.year, fecha_ida.month, fecha_ida.day)
            if clave not in eventos:
                eventos[clave] = []
            if r not in eventos[clave]:
                eventos[clave].append(r)

    with open("reservas.json", "w", encoding="utf-8") as f:
        json.dump({"reservas": reservas_validas}, f, indent=4, ensure_ascii=False)

def abrir_calendario():
    calendario_win = tk.Toplevel()
    calendario_win.title("Calendario de Excursiones")
    calendario_win.attributes("-fullscreen", True)

    year = datetime.now().year
    month = datetime.now().month

    frame = tk.Frame(calendario_win)
    frame.pack(expand=True)

    cargar_reservas()

    def mostrar_mes(y, m):
        for widget in frame.winfo_children():
            widget.destroy()

        encabezado = tk.Label(frame, text=f"{calendar.month_name[m]} {y}", font=("Arial", 24, "bold"))
        encabezado.grid(row=0, column=0, columnspan=7, pady=20)

        btn_prev = tk.Button(frame, text="⬅️ Mes anterior", command=lambda: cambiar_mes(-1))
        btn_prev.grid(row=1, column=0, columnspan=3, pady=10)

        btn_next = tk.Button(frame, text="Mes siguiente ➡️", command=lambda: cambiar_mes(1))
        btn_next.grid(row=1, column=4, columnspan=3, pady=10)

        dias_semana = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        for j, dia_sem in enumerate(dias_semana):
            lbl = tk.Label(frame, text=dia_sem, font=("Arial", 14, "bold"), width=12, height=2)
            lbl.grid(row=2, column=j)

        cal = calendar.monthcalendar(y, m)
        try:
            with open("reservas.json", "r", encoding="utf-8") as f:
                reservas = json.load(f)["reservas"]
        except FileNotFoundError:
            reservas = []

        for i, semana in enumerate(cal):
            for j, dia in enumerate(semana):
                if dia == 0:
                    lbl = tk.Label(frame, text="", width=12, height=4, bg="lightgray", relief="ridge")
                    lbl.grid(row=i+3, column=j)
                else:
                    fecha = datetime(y, m, dia).date()
                    ocupados, libres = calcular_ocupacion(fecha, reservas)

                    texto = f"{dia}\n{ocupados}/2 ocupados"
                    if ocupados > 0:
                        btn = tk.Button(frame, text=texto, width=12, height=4,
                                        bg="lightgreen" if ocupados < 2 else "tomato",
                                        command=lambda d=dia: mostrar_eventos(y, m, d))
                        btn.grid(row=i+3, column=j)
                    else:
                        lbl = tk.Label(frame, text=texto, width=12, height=4, bg="white", relief="ridge")
                        lbl.grid(row=i+3, column=j)

        btn_regresar = tk.Button(frame, text="⬅️ Regresar", font=("Arial", 14), command=calendario_win.destroy)
        btn_regresar.grid(row=len(cal)+4, column=0, columnspan=7, pady=20)

    def cambiar_mes(delta):
        nonlocal year, month
        month += delta
        if month < 1:
            month = 12
            year -= 1
        elif month > 12:
            month = 1
            year += 1
        mostrar_mes(year, month)

    mostrar_mes(year, month)

def mostrar_eventos(y, m, d):
    clave = (y, m, d)
    lista_eventos = eventos.get(clave, [])

    detalles = tk.Toplevel()
    detalles.title(f"Eventos del {d}/{m}/{y}")
    detalles.geometry("600x500")

    try:
        with open("reservas.json", "r", encoding="utf-8") as f:
            reservas = json.load(f)["reservas"]
    except FileNotFoundError:
        reservas = []

    fecha = datetime(y, m, d).date()
    ocupados, libres = calcular_ocupacion(fecha, reservas)

    resumen = tk.Label(detalles, text=f"Capacidad: 2 vehículos | Ocupados: {ocupados} | Libres: {libres}",
                       font=("Arial", 14, "bold"), fg="blue")
    resumen.pack(pady=10)

    if not lista_eventos:
        lbl = tk.Label(detalles, text="No hay eventos en este día.", font=("Arial", 12))
        lbl.pack(pady=20)
    else:
        for ev in lista_eventos:
            frame_ev = tk.Frame(detalles, relief="groove", bd=2, padx=10, pady=10)
            frame_ev.pack(pady=10, fill="x")

            info = f"""
            Evento: {ev['nombre']}
            Fecha ida: {ev['fecha_ida']}
            Fecha regreso: {ev['fecha_regreso']}
            Duración: {ev['duracion']}
            Horario recogida: {ev['horario_recogida']}
            Punto recogida: {ev['punto_recogida']}
            Personas en esta reserva: {ev['personas']}
            Costo total: ${ev['costo']}
            """

            lbl = tk.Label(frame_ev, text=info, justify="left", font=("Arial", 12))
            lbl.pack(side="left", padx=10)

            def eliminar_reserva(ev=ev):
                nuevas_reservas = [r for r in reservas if not (
                    r["nombre"] == ev["nombre"] and r["fecha_ida"] == ev["fecha_ida"]
                )]
                with open("reservas.json", "w", encoding="utf-8") as f:
                    json.dump({"reservas": nuevas_reservas}, f, indent=4, ensure_ascii=False)

                if clave in eventos and ev in eventos[clave]:
                    eventos[clave].remove(ev)
                    if not eventos[clave]:
                        del eventos[clave]

                messagebox.showinfo("Eliminado", "La reserva ha sido eliminada correctamente.")
                detalles.destroy()

            btn_eliminar = tk.Button(frame_ev, text="🗑️ Eliminar", font=("Arial", 12), fg="red",
                                     command=eliminar_reserva)
            btn_eliminar.pack(side="right", padx=10)

    btn_regresar = tk.Button(detalles, text="⬅️ Regresar", command=detalles.destroy)
    btn_regresar.pack(pady=10)
