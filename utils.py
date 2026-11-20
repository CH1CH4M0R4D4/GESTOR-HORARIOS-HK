import os 
from PIL import Image, ImageTk

#Ruta de la carpeta assets
ASSETS_DIR = os.path.join(os.path.dirname(__file__), 'assets')

def cargar_icono(nombre, tamaño =(20, 20), color_blanco = True):           # Carga un ícono PNG, le quita el fondo negro y lo convierte a blanco para el sidebar.
    ruta = os.path.join(ASSETS_DIR, nombre)
    img =( Image.open(ruta).convert('RGBA'))
    img = img.resize(tamaño, Image.Resampling.LANCZOS)
    
    if color_blanco:
        datos = img.getdata()
        nuevos_datos = []
        for pixel in datos:
            r, g, b, a = pixel              # Si el pixel es muy oscuro, fondo negro sera transparente
            
            if r < 30 and g < 30 and b < 30:
                nuevos_datos.append((0, 0, 0, 0))
            else:                           # Convertir a blanco manteniendo la transparencia
                nuevos_datos.append((255, 255, 255, a))
        img.putdata(nuevos_datos)
        
        return ImageTk.PhotoImage(img)
    
def cargar_logo ( tamaño = (120, 96)):
    ruta = os.path.join(ASSETS_DIR, 'Logo_hiper.png')
    img = Image.open(ruta).convert('RGBA')
    img = img.resize(tamaño, Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)