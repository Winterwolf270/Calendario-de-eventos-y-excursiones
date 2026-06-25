import tkinter as tk
import guia
import agregar
import calendario

def main():
    root = tk.Tk()
    root.title("Sistema de Excursiones")
    root.attributes("-fullscreen", True)

    titulo = tk.Label(root, text="Excursiones y eventos", font=("Arial", 28, "bold"))
    titulo.pack(pady=40)

    # Botón Guía
    btn_guia = tk.Button(root, text="Guía de Excursiones", font=("Arial", 18),
                         width=30, height=2, command=guia.abrir_guia)
    btn_guia.pack(pady=20)

    # Botón Agregar
    btn_agregar = tk.Button(root, text="Agregar Reserva", font=("Arial", 18),
                            width=30, height=2, command=agregar.abrir_agregar)
    btn_agregar.pack(pady=20)

    # Botón Calendario
    btn_calendario = tk.Button(root, text="Calendario de Reservas", font=("Arial", 18),
                               width=30, height=2, command=calendario.abrir_calendario)
    btn_calendario.pack(pady=20)

    # Botón Salir
    btn_salir = tk.Button(root, text="Salir", font=("Arial", 18),
                          width=30, height=2, command=root.destroy)
    btn_salir.pack(pady=40)

    root.mainloop()

if __name__ == "__main__":
    main()
