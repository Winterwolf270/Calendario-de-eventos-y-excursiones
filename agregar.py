import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import json
import calendario
from logica import calcular_ocupacion

def cargar_eventos():
    with open("eventos.json", "r", encoding="utf-8") as f:
        datos = json.load(f)
    return datos["eventos"]

def abrir_agregar():
    agregar = tk.Toplevel()
    agregar.title("Agregar Reserva")
    agregar.attributes("-fullscreen", True)

    titulo = tk.Label(agregar, text="Agregar Nuevo Evento", font=("Arial", 24, "bold"))
    titulo.pack(pady=20)

    frame = tk.Frame(agregar)
    frame.pack(pady=20)

    eventos = cargar_eventos()
    nombres_eventos = [e["nombre"] for e in eventos]

    # Selección de evento
    tk.Label(frame, text="Evento:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    evento_var = tk.StringVar(value=nombres_eventos[0])
    evento_menu = ttk.Combobox(frame, textvariable=evento_var, values=nombres_eventos, state="readonly")
    evento_menu.grid(row=0, column=1, padx=5, pady=5)

    # Fecha de ida
    tk.Label(frame, text="Fecha de ida:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    fecha_ida_var = tk.StringVar()
    hoy = datetime.now().date()
    fechas_validas = [(hoy + timedelta(days=i)).strftime("%d/%m/%Y") for i in range(1, 365)]
    fecha_ida_menu = ttk.Combobox(frame, textvariable=fecha_ida_var, values=fechas_validas, state="readonly")
    fecha_ida_menu.grid(row=1, column=1, padx=5, pady=5)

    # Número de personas
    tk.Label(frame, text="Número de personas:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    personas_var = tk.StringVar(value="1")
    personas_menu = ttk.Combobox(frame, textvariable=personas_var, values=[str(i) for i in range(1, 21)], state="readonly")
    personas_menu.grid(row=2, column=1, padx=5, pady=5)

    # Aviso visual dinámico
    aviso_label = tk.Label(frame, text="🚍 Selecciona evento y fecha para ver disponibilidad", font=("Arial", 12), fg="blue")
    aviso_label.grid(row=3, column=0, columnspan=2, pady=10)

    def actualizar_aviso(*args):
        try:
            nombre = evento_var.get()
            fecha_ida = datetime.strptime(fecha_ida_var.get(), "%d/%m/%Y").date()
            with open("reservas.json", "r", encoding="utf-8") as f:
                datos = json.load(f)
            reservas = datos["reservas"]

            evento_info = next(e for e in eventos if e["nombre"] == nombre)

            ocupados_hoy, libres_hoy = calcular_ocupacion(fecha_ida, reservas)
            texto = f"Día seleccionado → {ocupados_hoy}/2 ocupados ({libres_hoy} libres)"

            # Si dura 1 día, mostrar también el día siguiente
            if "duracion" in evento_info and evento_info["duracion"] == 1:
                dia_siguiente = fecha_ida + timedelta(days=1)
                ocupados_manana, libres_manana = calcular_ocupacion(dia_siguiente, reservas)
                texto += f"\nDía siguiente → {ocupados_manana}/2 ocupados ({libres_manana} libres)"

            # Colores según disponibilidad
            if libres_hoy == 0:
                aviso_label.config(text=texto, fg="red")
            elif libres_hoy == 1:
                aviso_label.config(text=texto, fg="orange")
            else:
                aviso_label.config(text=texto, fg="green")

        except Exception:
            aviso_label.config(text="🚍 Selecciona evento y fecha para ver disponibilidad", fg="blue")

    # Vincular cambios
    evento_var.trace("w", actualizar_aviso)
    fecha_ida_var.trace("w", actualizar_aviso)

    def guardar_evento():
        try:
            nombre = evento_var.get()
            fecha_ida = datetime.strptime(fecha_ida_var.get(), "%d/%m/%Y").date()
            personas = int(personas_var.get())

            if fecha_ida < hoy:
                messagebox.showerror("Error", "No se puede reservar una fecha anterior al día actual.")
                return

            evento_info = next(e for e in eventos if e["nombre"] == nombre)

            if "duracion" in evento_info:
                fecha_regreso = fecha_ida + timedelta(days=evento_info["duracion"] - 1)
                duracion_texto = f"{evento_info['duracion']} día(s)"
            else:
                fecha_regreso = None
                duracion_texto = f"{evento_info['duracion_horas']} horas"

            costo_total = evento_info["costo_por_persona"] * personas

            try:
                with open("reservas.json", "r", encoding="utf-8") as f:
                    datos = json.load(f)
            except FileNotFoundError:
                datos = {"reservas": []}

            # Validar ocupación real del día elegido
            ocupados_hoy, libres_hoy = calcular_ocupacion(fecha_ida, datos["reservas"])
            if libres_hoy <= 0:
                messagebox.showerror("Error", f"El día {fecha_ida.strftime('%d/%m/%Y')} ya no tiene transporte disponible.")
                return

            # Validar día siguiente si dura 1 día
            if "duracion" in evento_info and evento_info["duracion"] == 1:
                dia_siguiente = fecha_ida + timedelta(days=1)
                ocupados_manana, libres_manana = calcular_ocupacion(dia_siguiente, datos["reservas"])
                if libres_manana <= 0:
                    messagebox.showerror("Error", f"No se puede agregar este evento porque el día siguiente ({dia_siguiente.strftime('%d/%m/%Y')}) ya está sin transporte.")
                    return

            nuevo_evento = {
                "nombre": nombre,
                "fecha_ida": fecha_ida.strftime("%d/%m/%Y"),
                "fecha_regreso": fecha_regreso.strftime("%d/%m/%Y") if fecha_regreso else "N/A",
                "duracion": duracion_texto,
                "horario_recogida": evento_info["horario_recogida"],
                "punto_recogida": evento_info["punto_recogida"],
                "personas": personas,
                "costo": costo_total
            }

            clave = (fecha_ida.year, fecha_ida.month, fecha_ida.day)
            if clave not in calendario.eventos:
                calendario.eventos[clave] = []
            calendario.eventos[clave].append(nuevo_evento)

            datos["reservas"].append(nuevo_evento)
            with open("reservas.json", "w", encoding="utf-8") as f:
                json.dump(datos, f, indent=4, ensure_ascii=False)

            messagebox.showinfo("Éxito", "Reserva agregada correctamente.")
            agregar.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Datos inválidos: {e}")

    btn_guardar = tk.Button(agregar, text="💾 Guardar", font=("Arial", 14), command=guardar_evento)
    btn_guardar.pack(pady=10)

    btn_regresar = tk.Button(agregar, text="⬅️ Regresar", font=("Arial", 14), command=agregar.destroy)
    btn_regresar.pack(pady=10)
