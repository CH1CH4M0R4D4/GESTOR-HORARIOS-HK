import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.horario_model import HorarioModel
import tkinter as tk
from tkinter import messagebox
import math
from utils import cargar_icono, cargar_logo
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from controllers.panel_controller import PanelController
# ── Paleta modo claro ─────────────────────────────────────────

C_LIGHT = {
    'bg':         '#F5F0F0',
    'card':       '#FFFFFF',
    'card2':      '#FDE8E8',
    'border':     '#F0D8D8',
    'sidebar':    '#CC1C1C',
    'header':     '#FFFFFF',
    'text':       '#1A0505',
    'text_dim':   '#993030',
    'text_muted': '#C08080',
    'red':        '#CC1C1C',
    'green':      '#2D8F2D',
    'white':      '#FFFFFF',
    'ok':         '#1E8449',
    'ok_bg':      '#E8F5E9',
    'warn':       '#B7770D',
    'warn_bg':    '#FFF8E1',
    'none_col':   '#CC1C1C',
    'none_bg':    '#FDE8E8',
}

# ── Paleta modo oscuro ────────────────────────────────────────
C_DARK = {
    
    'bg':         '#0F0808',
    'card':       '#1E0808',
    'card2':      '#2E0808',
    'border':     '#4A1818',
    'sidebar':    '#CC1C1C',
    'header':     '#2A0A0A',
    'text':       '#F0D0D0',
    'text_dim':   '#C08080',
    'text_muted': '#884444',
    'red':        '#CC1C1C',
    'green':      '#2D8F2D',
    'white':      '#FFFFFF',
    'ok':         '#5DCA8A',
    'ok_bg':      '#0A2E14',
    'warn':       '#F0B429',
    'warn_bg':    '#2E1F00',
    'none_col':   '#F08080',
    'none_bg':    '#2E0808',
}

# ── Fuentes ───────────────────────────────────────────────────

FONT_TITLE  = ('Segoe UI', 15, 'bold')
FONT_HEADER = ('Segoe UI', 12, 'bold')
FONT_BODY   = ('Segoe UI', 11)
FONT_SMALL  = ('Segoe UI', 9)
FONT_BADGE  = ('Segoe UI', 8, 'bold')
FONT_TINY   = ('Segoe UI', 8)

class PanelView:
    def __init__(self, root, usuario, rol):
        self.root = root
        self.usuario = usuario
        self.rol = rol
        self.modo_oscuro = False
        self.C = C_LIGHT
        self.angle = 0.0
        self.controller: 'PanelController | None' = None
        self._iconos = {}
        self.horario_model = HorarioModel()
        self._cargar_iconos()
        self._build_ui()
        self._animate_logo()
    
    def _cargar_iconos(self):
        iconos_archivos ={
            'inicio':   'casa.png',
            'horarios': 'calendario.png',
            'personal': 'red.png',
            'parejas':  'pareja.png',
            'eventos':  'evento.png',
            'exportar': 'archivo-pdf.png',
            'config':   'ajustes.png',
        }
        for key, archivo in iconos_archivos.items():
            self._iconos[key] = cargar_icono(archivo, tamaño = (20, 20))
            
    def _build_ui(self):
        self.root.configure(background = self.C['bg'])
        self.main_frame = tk.Frame(self.root, bg = self.C['bg'])
        self.main_frame.pack(fill = 'both', expand = True) 
        self._build_sidebar()
        self._build_content()
        
    def _build_sidebar(self):           #marco del sidebar  
        self.sidebar = tk.Frame(
            self.main_frame,
            bg=self.C['sidebar'],
            width = 210
        )        
        self.sidebar.pack(side = 'left', fill = 'y')
        self.sidebar.pack_propagate(False)
        
        #Canvas del logo animado miniatura
        
        self.sidebar_canvas = tk.Canvas(
            self.sidebar,
            width = 140, height= 110,
            bg = self.C['sidebar'],
            highlightthickness = 0
        )
        self.sidebar_canvas.pack(pady = (20, 4))
        
        # NOMBRE DE LA APP
        tk.Label(
            self.sidebar,
            text = 'Gestor de Horarios Hiper Kosto',
            font = FONT_TINY,
            bg=self.C['sidebar'],
            fg = 'white'
        ).pack(pady = (0,16))
        
        # LINEA DIVISORA
        tk.Frame(
            self.sidebar,
            bg = 'white',
            height = 1
        ).pack(fill = 'x', padx = 20, pady = (0, 12))
        
        #Botones de Navegacion
        self.nav_buttons = {}
        nav_items = [
               ('inicio',   'Inicio'),
            ('horarios', 'Horarios'),
            ('personal', 'Personal'),
            ('parejas',  'restricciones'),
            ('eventos',  'Eventos Especiales'),
            ('exportar', 'Exportar PDF'),
            ('config',   'Configuración'),
        ]
        
        for key, label in nav_items:
            btn = tk.Button(
                self.sidebar,
                text =f'    {label}',
                image = self._iconos[key],
                compound = 'left',
                font = FONT_SMALL,
                bg = self.C['sidebar'],
                fg = self.C['white'],
                activebackground = '#AA1515',
                activeforeground = self.C['white'],
                relief = 'flat',
                anchor = 'w',
                pady= 10,
                padx = 16,
                cursor = 'hand2',
                bd = 0,
                command = lambda k= key: self.controller.cambiar_seccion(k)
            )
            
            btn.pack(fill ='x')
            self.nav_buttons[key] = btn
        
        self._set_nav_activo('inicio')
    
    # footer
        tk.Label(
        self.sidebar,
        text = 'powered by: CH1CH4_M0R4D4',
            font = FONT_TINY,
            bg = self.C['sidebar'],
            fg = '#aa6666',
        ).pack(side ='bottom', pady = 10)
        
    def _set_nav_activo(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(bg = '#AA1515', fg = self.C['white'])
            else:
                btn.configure(bg =self.C['sidebar'], fg=self.C['white'])
    
    def _build_content(self):           #marco derecho
        
        self.content_frame = tk.Frame(
            self.main_frame,
            bg = self.C['bg']
        )
        self.content_frame.pack(side = 'left', fill = 'both', expand = True)
        
        self._build_header()
        self._build_body()
    
    #  BARRA SUPERIOR
    def _build_header(self):
        self.header= tk.Frame(
            self.content_frame,
            bg = self.C['header'],
            height= 60
        )
        self.header.pack(fill='x')
        self.header.pack_propagate(False)
    
    # SALUDO PERSONALIZADO
    
        saludo_frame = tk.Frame(self.header, bg = self.C['header'])
        saludo_frame.pack(side = 'left', padx = 24, pady = 10)
        
        tk.Label(
            saludo_frame,
            text='¿Qué vamos a hacer hoy?',
            font = FONT_SMALL,
            bg = self.C['header'],
            fg = self.C['text_dim']
        ).pack(anchor='w')
    
        self.lbl_nombre = tk.Label(
            saludo_frame,
            text = f'Bienvenido/a, {self.usuario}  🙌🏽',
            font = FONT_HEADER,
            bg = self.C['header'],
            fg=self.C['text']
        )
        self.lbl_nombre.pack(anchor ='w')

    # Lado derecho del header
    
        right_frame = tk.Frame(self.header, bg=self.C['header'])
        right_frame.pack(side = 'right', padx = 24)
        
    # Badge del rol
    
        self.lbl_rol = tk.Label(
            right_frame,
            text= self.rol,
            font =FONT_BADGE,
            bg = self.C['none_bg'],
            fg = self.C['red'],
            padx = 10, pady = 4
    )
        self.lbl_rol.pack(side='left', padx = (0, 12))
        
        # Switch modo oscuro/ claro 
        
        switch_frame = tk.Frame(right_frame, bg = self.C['header'])
        switch_frame.pack(side = 'left')
        
        self.lbl_modo = tk.Label(
            switch_frame,
            text = 'Modo Oscuro',
            font = FONT_SMALL,
            bg = self.C['header'],
            fg = self.C['text_dim']
        )
        self.lbl_modo.pack(side = 'left', padx =(0, 6))
        
        #Canva del switch toggle
        
        self.switch_canvas = tk.Canvas(
            switch_frame,
            width = 40, height = 20,
            bg = self.C['header'],
            highlightthickness = 0,
            cursor = 'hand2'
        )
        
        self.switch_canvas.pack(side = 'left')
        self.switch_canvas.bind('<Button-1>', lambda e: self.controller.toggle_modo())
        self._draw_switch()
    
    def _build_body(self):
    # Marco del cuerpo scrollable
        self.body_frame = tk.Frame(
            self.content_frame,
            bg = self.C['bg']
        )
        self.body_frame.pack(fill = 'both', expand = True, padx = 24, pady = 20)
        
#________________________Tarjeta de bienvenida__________________

        self.welcome = tk.Frame(
            self.body_frame,
            bg = self.C['red'],
            pady= 20, padx = 24
        )
        self.welcome.pack(fill = 'x', pady = (0, 20))
        
    # TEXTO IZQUIERDO
    
        self.left_w = tk.Frame(self.welcome, bg = self.C['red'])
        self.left_w.pack(side='left', fill = 'both', expand = True)
        
        self.lbl_fecha = tk.Label(
            self.left_w,
            text=self.horario_model.get_info_semana_actual()['label'],
            font = FONT_SMALL,
            bg = self.C['red'],
            fg = '#ffaaaa'
        )
        self.lbl_fecha.pack(anchor = 'w')
        
        self.lbl_titulo_bienvenida = tk.Label(
            self.left_w,
            text = 'Qué horario vamos a crear hoy?',
            font = FONT_TITLE,
            bg = self.C['red'],
            fg = self.C['white']
        )
        self.lbl_titulo_bienvenida.pack(anchor = 'w', pady = (4, 0))
    
    # BOTON DE CREAR NUEVO HORARIO
        self.btn_crear = tk.Button(
            self.welcome,
            text = '+ Crear horario',
            font = FONT_BODY,
            bg = self.C['white'],
            fg = self.C['red'],
            activebackground = self.C['card2'],
            activeforeground = self.C['red'],
            relief = 'flat',
            cursor = 'hand2',
            padx = 16, pady = 8,
            command=lambda: self.controller.abrir_crear_horario()
        )
        self.btn_crear.pack(side = 'right')
    
    # Titulo Semaforo

        self.lbl_semaforo = tk.Label(
            self.body_frame,
            text = 'ESTADO DE HORARIOS - MAYO 2026',
            font = FONT_BADGE,
            bg = self.C['bg'],
            fg = self.C['text_dim']
        )
        self.lbl_semaforo.pack(anchor = 'w', pady = (0, 10))
    
    # Grid de areas
    
        self.grid_frame = tk.Frame( self.body_frame, bg = self.C['bg'])
        self.grid_frame.pack(fill = 'both', expand = True)
        
    # Datos de ejemplo — luego el controller los actualiza
        areas = [
            ('🧾 Cajeros',        'warn', 'Creado hasta el 15 de mayo'),
            ('👔 Prendas',        'ok',   'Creado hasta el 31 de mayo'),
            ('🥩 Carnicería',     'none', 'No se ha creado aún'),
            ('🛒 Surtidores',     'ok',   'Creado hasta el 31 de mayo'),
            ('🧊 Cuarto Frío',    'ok',   'Creado hasta el 31 de mayo'),
            ('🥦 Fruver',         'warn', 'Creado hasta el 18 de mayo'),
            ('📦 Bodega',         'ok',   'Creado hasta el 31 de mayo'),
            ('👔 Supervisores',   'none', 'No se ha creado aún'),
            ('🏢 Administración', 'ok',   'Creado hasta el 31 de mayo'),
        ]

        self.area_cards   = []
        self.area_nombre  = []
        self.area_detalle = []
        self.area_badge   = []

        for i, (nombre, estado, detalle) in enumerate(areas):
            fila = i // 3
            col  = i % 3
            card, lbl_n, lbl_d, lbl_b = self._crear_area_card(
            self.grid_frame, nombre, estado, detalle
    )
            card.grid(row=fila, column=col, padx=8, pady=8, sticky='nsew')
            self.area_cards.append(card)
            self.area_nombre.append(lbl_n)
            self.area_detalle.append(lbl_d)
            self.area_badge.append(lbl_b)

        for card in self.area_cards:
            card.configure(
                bg=self.C['card'],
                highlightbackground=self.C['border']
            )
            for widget in card.winfo_children():
                if isinstance(widget, tk.Frame):
                    widget.configure(bg=self.C['card'])
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Label):
                            current_bg = child.cget('bg')
                            # No tocar los badges de colores
                            if current_bg not in [
                                self.C['ok_bg'], self.C['warn_bg'],
                                self.C['none_bg'], '#E8F5E9',
                                '#FFF8E1', '#FDE8E8',
                                '#0A2E14', '#2E1F00', '#2E0808'
                            ]:
                                child.configure(
                                    bg=self.C['card'],
                                    fg=self.C['text']
                                )
                elif isinstance(widget, tk.Label):
                    widget.configure(
                        bg=self.C['card'],
                        fg=self.C['text_dim']
                    )
                    
        # Hacer columnas expandibles
        for col in range(3):
            self.grid_frame.columnconfigure(col, weight=1)
        
    def _crear_area_card(self, parent, nombre, estado, detalle):
       
        # COLORES SEGUN ESTADO DEL SEMAFORO
        estados = {
            'ok':   { 'text':'✓ Al día', 'fg':self.C['ok'], 'bg':self.C['ok_bg'] },
            'warn': { 'text':'⚠️ Por Vencer', 'fg':self.C['warn'], 'bg':self.C ['warn_bg'] },
            'none': { 'text':'❌ Sin horario', 'fg':self.C['none_col'], 'bg':self.C['none_bg'] },
        }
        e = estados[estado]
        
        # Card
         
        card = tk.Frame(
            parent,
            bg = self.C['card'],
            padx = 14, pady = 12,
            highlightthickness= 1,
            highlightbackground= self.C['border']
        )
    # NOMBRE Y BADGE, FILA SUPERIOR

        top = tk.Frame(card, bg = self.C['card'])
        top.pack(fill = 'x')
        
        lbl_nombre = tk.Label(
            top,
            text=nombre,
            font=FONT_BADGE,
            bg=self.C['card'],
            fg=self.C['text']
        )
        lbl_nombre.pack(side='left')

        lbl_badge = tk.Label(
            top,
            text=e['text'],
            font=FONT_TINY,
            bg=e['bg'],
            fg=e['fg'],
            padx=8, pady=2
        )
        lbl_badge.pack(side='right')

        lbl_detalle = tk.Label(
            card,
            text=detalle,
            font=FONT_TINY,
            bg=self.C['card'],
            fg=self.C['text_dim'],
            anchor='w'
        )
        lbl_detalle.pack(fill='x', pady=(4, 0))

        return card, lbl_nombre, lbl_detalle, lbl_badge
    
    def _draw_switch(self):
        self.switch_canvas.delete('all')
        if self.modo_oscuro:
            # switch activado - rojo
            self.switch_canvas.create_rectangle(
                0, 2, 40, 18,
                fill = self.C['red'],
                outline = '', width = 0
            )

    # Circulo  Derecha
            self.switch_canvas.create_oval(
                22, 2, 38, 18,
                fill = self.C['white'], outline = ''
            )
        else:
            # switch desactivado - gris
            self.switch_canvas.create_rectangle(
                0, 2, 40, 18,
                fill = '#CCCCCC',
                outline = '', width = 0
            )
    # Circulo Izquierda
            self.switch_canvas.create_oval(
                2, 2, 18, 18,
                fill = self.C['white'], outline = ''
            )   
    def _animate_logo(self):
        self._draw_sidebar_logo()
        self.angle += 0.008
        self.root.after(16, self._animate_logo)
        
    def _draw_sidebar_logo(self):
        self.sidebar_canvas.delete('all')
        cx, cy         = 70, 55
        rx_out, ry_out = 58, 42
        rx_red, ry_red = 48, 34
        rx_brd, ry_brd = 45, 31

        arc_span = math.pi * 1.28
        alpha    = self._calc_alpha()

        for offset in [0, math.pi]:
            start  = self.angle - math.pi * 0.15 + offset
            end    = start + arc_span
            steps  = 80
            points = []
            for i in range(steps + 1):
                a = start + (arc_span * i) / steps
                x = cx + rx_out * math.cos(a)
                y = cy + ry_out * math.sin(a)
                points.append((x, y))

            for i in range(len(points) - 1):
                t = i / (len(points) - 1)
                if t < 0.1:
                    seg_alpha = t / 0.1
                elif t > 0.9:
                    seg_alpha = (1.0 - t) / 0.1
                else:
                    seg_alpha = 1.0
                seg_alpha *= alpha
                color = self._alpha_color_sidebar(seg_alpha)
                x0, y0 = points[i]
                x1, y1 = points[i + 1]
                self.sidebar_canvas.create_line(
                    x0, y0, x1, y1,
                    fill=color, width=5, capstyle='butt'
                )
    # flecha fuera del loop
        self._draw_sidebar_arrow(cx, cy, rx_out, ry_out, end, alpha)
        
    # Ovalo rojo
        self.sidebar_canvas.create_oval(
            cx - rx_red, cy - ry_red,
            cx + rx_red, cy + ry_red,
            fill = '#CC1C1C', 
            outline = ''
        )
    # Borde blanco
        self.sidebar_canvas.create_oval(
            cx - rx_brd, cy - ry_brd,
            cx + rx_brd, cy + ry_brd,
            fill = '',outline = self.C['white'], width = 3
        )   
    # BORDE DEL TEXTO
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            self.sidebar_canvas.create_text(
                cx + dx, cy + 2 + dy,
                text = 'Hiper Kosto',
                font = ('Segoe UI', 18, 'bold'),
                fill = self.C['white']
            )
    # Texto Hiper
        self.sidebar_canvas.create_text(
            cx, cy + 2,
            text = 'Hiper Kosto',
            font = ('Segoe UI', 18, 'bold'),
            fill = '#2D8F2D'
        )
    
    def _draw_sidebar_arrow(self, cx, cy, rx, ry, angle, alpha):
        
        tx = -rx * math.sin(angle)
        ty =  ry * math.cos(angle)
        length = math.sqrt(tx*tx + ty*ty)
        ux, uy = tx/length, ty/length
        px, py = -uy, ux

        base_x = cx + rx * math.cos(angle)
        base_y = cy + ry * math.sin(angle)
        tip_x  = base_x + ux * 9
        tip_y  = base_y + uy * 9

        color = self._alpha_color_sidebar(alpha)
        self.sidebar_canvas.create_polygon(
            tip_x,           tip_y,
            base_x + px * 5, base_y + py * 5,
            base_x - px * 5, base_y - py * 5,
            fill=color, outline=''
        )

    def _calc_alpha(self):
        cycle = math.pi * 2
        phase = self.angle % cycle
        if phase < 0.25:
            return phase / 0.25
        elif phase < 5.6:
            return 1.0
        else:
            return max(0.0, 1.0 - (phase - 5.6) / (cycle - 5.6))

    def _alpha_color_sidebar(self, alpha):
        alpha = max(0.0, min(1.0, alpha))
        r, g, b    = 0x2D, 0x8F, 0x2D   # verde
        br, bg, bb = 0xCC, 0x1C, 0x1C   # rojo sidebar
        fr = int(br + (r - br) * alpha)
        fg = int(bg + (g - bg) * alpha)
        fb = int(bb + (b - bb) * alpha)
        return f'#{fr:02x}{fg:02x}{fb:02x}'

    def actualizar_modo(self):
        
        """Actualiza colores al cambiar modo oscuro/claro."""
        
        self.C = C_DARK if self.modo_oscuro else C_LIGHT

        # Ventana principal
        self.root.configure(background=self.C['bg'])
        self.main_frame.configure(bg=self.C['bg'])

        # Sidebar — siempre rojo, no cambia, solo actualizamos el canvas
        self._draw_switch()

        # Header
        self.header.configure(bg=self.C['header'])
        self.lbl_nombre.configure(
            bg=self.C['header'], fg=self.C['text']
        )
        self.lbl_rol.configure(
            bg=self.C['none_bg'], fg=self.C['red']
        )
        self.lbl_modo.configure(
            text='Modo claro' if self.modo_oscuro else 'Modo oscuro',
            bg=self.C['header'], fg=self.C['text_dim']
        )
        self.switch_canvas.configure(bg=self.C['header'])

        # Body
        self.body_frame.configure(bg=self.C['bg'])
        self.content_frame.configure(bg=self.C['bg'])
        self.grid_frame.configure(bg=self.C['bg'])
        
        # Frame del saludo
        for widget in self.content_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.configure(bg=self.C['header'])
                for child in widget.winfo_children():
                    if isinstance(child, tk.Frame):
                        child.configure(bg=self.C['header'])
                        for subchild in child.winfo_children():
                            if isinstance(subchild, tk.Label):
                                subchild.configure(
                                    bg=self.C['header'],
                                    fg=self.C['text']
                                )

        # Botón crear horario
        self.btn_crear.configure(
            bg=self.C['white'],
            fg=self.C['red']
        )

        # Frame de bienvenida — título semáforo
        for widget in self.body_frame.winfo_children():
            if isinstance(widget, tk.Label):
                widget.configure(
                    bg=self.C['bg'],
                    fg=self.C['text_dim']
                )
            elif isinstance(widget, tk.Frame):
                # Tarjeta de bienvenida roja — no cambiar
                pass

        # Tarjetas de áreas
        for card in self.area_cards:
            card.configure(
                bg=self.C['card'],
                highlightbackground=self.C['border']
            )
            for widget in card.winfo_children():
                if isinstance(widget, tk.Frame):
                    widget.configure(bg=self.C['card'])
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Label):
                            # Solo actualizamos labels que no son badges
                            if child.cget('padx') == 0:
                                child.configure(
                                    bg=self.C['card'],
                                    fg=self.C['text']
                                )
                elif isinstance(widget, tk.Label):
                    widget.configure(
                        bg=self.C['card'],
                        fg=self.C['text_dim']
                    )

        # Título semáforo
        for widget in self.body_frame.winfo_children():
            if isinstance(widget, tk.Label):
                widget.configure(
                    bg=self.C['bg'],
                    fg=self.C['text_dim']
                )
        # Forzar color del saludo
        self.lbl_nombre.configure(
            bg=self.C['header'],
            fg=self.C['text']
        )

        # Welcome — siempre rojo
        self.welcome.configure(bg=self.C['red'])
        self.left_w.configure(bg=self.C['red'])
        self.lbl_fecha.configure(bg=self.C['red'], fg='#ffaaaa')
        self.lbl_titulo_bienvenida.configure(bg=self.C['red'], fg=self.C['white'])
        self.btn_crear.configure(bg=self.C['white'], fg=self.C['red'])

        # Semáforo título
        self.lbl_semaforo.configure(
            bg=self.C['bg'], fg=self.C['text_dim']
        )

        # Tarjetas
        for i, card in enumerate(self.area_cards):
            card.configure(
                bg=self.C['card'],
                highlightbackground=self.C['border']
            )
            self.area_nombre[i].configure(
                bg=self.C['card'], fg=self.C['text']
            )
            self.area_detalle[i].configure(
                bg=self.C['card'], fg=self.C['text_dim']
            )