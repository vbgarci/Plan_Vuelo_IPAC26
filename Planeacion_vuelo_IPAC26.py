import math
import tkinter as tk
from tkinter.messagebox import showinfo, showerror
import tkintermapview 

# --- Configuración de la Ventana Principal ---
ventana = tk.Tk()
ventana.title("Planificación de Vuelo Fotogramétrico")
ventana.geometry("750x850")

myDict = {}

# --- Funciones de Notificación ---
def popup_showinfo():
    showinfo("¡Terminado!", "Proceso finalizado con éxito")

def popup_error(error_msg):
    showerror("Error", f"Ha ocurrido un error: {error_msg}")

# --- Función de Cálculos ---
def getcalculos():
    try: 
        # Limpiar el área de resultados
        texBox_result.delete(1.0, tk.END)
        
        # 1. Obtener valores de las cajas de texto
        f = float(textBox_f.get())
        ancho_img_px = float(textBox_ancho_img.get())
        alto_img_px = float(textBox_alto_img.get())
        ancho_sen_mm = float(textBox_ancho_sen.get())
        alto_sen_mm = float(textBox_alto_sen.get())
        alt_vuelo = float(textBox_alt_vuelo.get())
        sol_long = float(textBox_sol_long.get()) / 100
        sol_tran = float(textBox_sol_tran.get()) / 100
        largo_parcela = float(textBox_largo_parcela.get())
        ancho_parcela = float(textBox_ancho_parcela.get())
        vel_vuelo = float(textBox_vel_vuelo.get())
        
        # 2. Cálculos base
        # Relación de escala
        E = (alt_vuelo * 1000) / f
        
        # Tamaño de píxel en el sensor
        tam_pixel_x = ancho_sen_mm / ancho_img_px
        
        # GSD (cm/pixel)
        gsd = (alt_vuelo * tam_pixel_x / f) * 100
        
        # Dimensiones de la imagen en terreno (Huella)
        ancho_img_terr = (ancho_sen_mm * alt_vuelo) / f
        alto_img_terr = (alto_sen_mm * alt_vuelo) / f
        
        # Base aérea (distancia entre fotos) y distancia entre pasadas
        base_aerea = alto_img_terr * (1 - sol_long)
        dist_pasadas = ancho_img_terr * (1 - sol_tran)
        
        # Logística
        n_pasadas = math.ceil(ancho_parcela / dist_pasadas)
        n_fotos_pasada = math.ceil(largo_parcela / base_aerea)
        n_fotos_vuelo = n_fotos_pasada * n_pasadas
        
        intervalo = base_aerea / vel_vuelo
        distancia_total = (n_pasadas * largo_parcela)
        duracion = (distancia_total / vel_vuelo) / 60

        # 3. Guardar resultados en el diccionario para mostrar
        myDict['GSD'] = ["GSD promedio", round(gsd, 2), 'cm/pixel']
        myDict['E'] = ['Escala del vuelo', f"1:{int(E)}", '']
        myDict['AnchoTerr'] = ["Ancho imagen terreno", round(ancho_img_terr, 2), 'm']
        myDict['AltoTerr'] = ["Alto imagen terreno", round(alto_img_terr, 2), 'm']
        myDict['BaseAerea'] = ["Base aérea (entre fotos)", round(base_aerea, 2), 'm']
        myDict['DistPasadas'] = ["Distancia entre líneas", round(dist_pasadas, 2), 'm']
        myDict['Intervalo'] = ["Intervalo de disparo", round(intervalo, 2), 's']
        myDict['NPasadas'] = ["Número de pasadas", n_pasadas, 'líneas']
        myDict['NFotos'] = ["Total de fotos", n_fotos_vuelo, 'fotos']
        myDict['DV'] = ["Distancia de vuelo aprox.", round(distancia_total, 2), 'm']
        myDict['Duracion'] = ["Duración estimada", round(duracion, 2), 'min']

        # 4. Mostrar en el Widget Text
        for key in myDict:
            dato = myDict[key]
            texto_linea = f"{dato[0]} = {dato[1]} {dato[2]}\n"
            texBox_result.insert(tk.END, texto_linea)
        
        texBox_result.insert(tk.END, "="*30 + "\n")

        # Llamar al mapa
        mostrar_mapa(largo_parcela, ancho_parcela)
        popup_showinfo()

    except Exception as e: 
        popup_error(str(e))

# --- Función del Mapa ---
def mostrar_mapa(largo_parc, ancho_parc):
    lat_centro = 14.0723
    lon_centro = -87.1921
    
    # Conversión aproximada de metros a grados
    delta_lat = (largo_parc / 2) / 111320
    delta_lon = (ancho_parc / 2) / (111320 * math.cos(math.radians(lat_centro)))
    
    rect_coords = [
        (lat_centro + delta_lat, lon_centro - delta_lon),
        (lat_centro + delta_lat, lon_centro + delta_lon),
        (lat_centro - delta_lat, lon_centro + delta_lon),
        (lat_centro - delta_lat, lon_centro - delta_lon),
        (lat_centro + delta_lat, lon_centro - delta_lon)
    ]
    
    mapa_win = tk.Toplevel(ventana)
    mapa_win.title("Área de Vuelo")
    mapa_win.geometry("600x600")
    
    mapa_widget = tkintermapview.TkinterMapView(mapa_win, width=600, height=600)
    mapa_widget.pack(fill='both', expand=True)
    mapa_widget.set_position(lat_centro, lon_centro)
    mapa_widget.set_zoom(17)
    mapa_widget.set_polygon(rect_coords, fill_color="pink", outline_color="red", border_width=2, name="Parcela")

# --- Interfaz Gráfica (Grid) ---
# Fila 0 y 1: Focal y Ancho Imagen
tk.Label(ventana, text="Distancia Focal (mm)").grid(row=0, column=0, padx=5, pady=5)
textBox_f = tk.Entry(ventana)
textBox_f.grid(row=1, column=0)
textBox_f.insert(0, "24")

tk.Label(ventana, text="Ancho imagen (pixel)").grid(row=0, column=1, padx=5, pady=5)
textBox_ancho_img = tk.Entry(ventana)
textBox_ancho_img.grid(row=1, column=1)
textBox_ancho_img.insert(0, "6000")

# Fila 2 y 3: Alto Imagen y Ancho Sensor
tk.Label(ventana, text="Alto de imagen (pixel)").grid(row=2, column=0, padx=5, pady=5)
textBox_alto_img = tk.Entry(ventana)
textBox_alto_img.grid(row=3, column=0)
textBox_alto_img.insert(0, "4000")

tk.Label(ventana, text="Ancho del sensor (mm)").grid(row=2, column=1, padx=5, pady=5)
textBox_ancho_sen = tk.Entry(ventana)
textBox_ancho_sen.grid(row=3, column=1)
textBox_ancho_sen.insert(0, "23.5")

# Fila 4 y 5: Alto Sensor y Altura Vuelo
tk.Label(ventana, text="Alto del sensor (mm)").grid(row=4, column=0, padx=5, pady=5)
textBox_alto_sen = tk.Entry(ventana)
textBox_alto_sen.grid(row=5, column=0)
textBox_alto_sen.insert(0, "15.6")

tk.Label(ventana, text="Altura del vuelo (m)").grid(row=4, column=1, padx=5, pady=5)
textBox_alt_vuelo = tk.Entry(ventana)
textBox_alt_vuelo.grid(row=5, column=1)
textBox_alt_vuelo.insert(0, "120")

# Fila 6 y 7: Solapes
tk.Label(ventana, text="Solape Longitudinal (%)").grid(row=6, column=0, padx=5, pady=5)
textBox_sol_long = tk.Entry(ventana)
textBox_sol_long.grid(row=7, column=0)
textBox_sol_long.insert(0, "80")

tk.Label(ventana, text="Solape Transversal (%)").grid(row=6, column=1, padx=5, pady=5)
textBox_sol_tran = tk.Entry(ventana)
textBox_sol_tran.grid(row=7, column=1)
textBox_sol_tran.insert(0, "60")

# Fila 8 y 9: Parcela y Velocidad
tk.Label(ventana, text="Largo Parcela (m)").grid(row=8, column=0, padx=5, pady=5)
textBox_largo_parcela = tk.Entry(ventana)
textBox_largo_parcela.grid(row=9, column=0)
textBox_largo_parcela.insert(0, "500")

tk.Label(ventana, text="Ancho Parcela (m)").grid(row=8, column=1, padx=5, pady=5)
textBox_ancho_parcela = tk.Entry(ventana)
textBox_ancho_parcela.grid(row=9, column=1)
textBox_ancho_parcela.insert(0, "300")

tk.Label(ventana, text="Velocidad (m/s)").grid(row=8, column=2, padx=5, pady=5)
textBox_vel_vuelo = tk.Entry(ventana)
textBox_vel_vuelo.grid(row=9, column=2)
textBox_vel_vuelo.insert(0, "10")

# Botón Calcular
boton1 = tk.Button(ventana, text="CALCULAR PLAN DE VUELO", command=getcalculos, bg="blue", fg="white", font=("Arial", 10, "bold"))
boton1.grid(row=10, column=0, columnspan=3, pady=20)

# Caja de resultados
texBox_result = tk.Text(ventana, bg='#333333', fg='white', font=("Courier New", 10))
texBox_result.grid(row=11, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

ventana.mainloop()
   

    
     


