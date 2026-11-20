import tkinter as tk
from tkinter import messagebox
import math
from version import VERSION, get_footer, get_version_string

#____ paleta de colores institucionales______-

C = {
    'bg':           '#0f0808',  #fondo oscuro
    'card':         '#1e0a0a',  #tarjeta de login
    'border':       '#4A1515',  #bordes
    'red':          '#CC1C1C',  #rojo institucional
    'green':        '#2d8f2d',  #verde institucional
    'white':        '#ffffff',  #blanco
    'text':         '#f0d0d0',  #texto claro
    'text_dim':     '#b07070',  #texto apagado
    'text_muted':   '#5a2020',  #texto muy apagado
    
}

#__ fuente de la letra__________

FONT_TITLE  = ('Segoe UI', 15, 'bold')
FONT_BODY   = ('Segoe UI', 11)
FONT_SMALL  = ('Segoe UI', 9)
FONT_BADGE  = ('Segoe UI', 8, 'bold')

class LoginView:
    def __init__(self, root):
        self.root = root
        self.controller = None
        self.angle = 0.0                #angulo de rotacion de las flechas
        self._build_ui()                #construye la pantaya
        self._animate()                 #loop de animacion
    
    def _build_ui(self):
        self.root.configure(bg = C ['bg'])
        
        # MARCO CENTRAL
        outer = tk.Frame(self.root, bg = C['bg'])
        outer.place(relx = 0.5, rely = 0.5, anchor = 'center')
        
        card = tk.Frame(outer, bg = C ['card'], padx = 44, pady = 36)
        card.pack()
        
        # BORDE DEL CARD
        card.configure(
            highlightthickness = 1,
            highlightbackground = C ['border'] 
        )
        
#_______________ canvas del logo______________
    
        self.canvas =tk.Canvas(
            card,
            width = 220, height = 176,
            bg = C ['card'],
            highlightthickness = 0 
        )
        self.canvas.pack(pady= (0, 8))
    
#_____________NOMBRE DE LA APP_______________

        tk.Label(
            card, text = 'Gestor de Horarios Hiperkosto S.A.S' ,
            font = FONT_TITLE, bg = C['card'], fg = C['text']
    ).pack()
    
        tk.Label(
            card,
            text ='¡Creciendo y sirviendo cada día más!' ,
            bg = C['card'], fg=C['text_muted'],
            font = ('Segoe UI', 9, 'italic') 
    ).pack(pady = (2, 20))

#_______________CAMPO DE USUARIO____________

        tk.Label(
        card, text ='Usuario',
        font=FONT_SMALL, bg=C['card'],
        fg=C['text_dim'], anchor='w'
    ).pack(fill='x', pady=(0, 4))
    
        self.user_var = tk.StringVar()
        self.user_combo = tk.OptionMenu(
            card, self.user_var,
            'Gerente General',
            'Subgerente',
            'Recursos Humanos',
            'Asistente de gerencia'
    )
    
        self.user_combo.configure(
            bg=C['card'], 
            fg=C['text'],
            activebackground=C['red'],
            activeforeground=C['white'],
            relief='flat', 
            width=28,
            font=FONT_BODY,
            bd = 0
    )   
        self.user_combo['menu'].configure(
            bg=C['card'],
            fg=C['text'],
            activebackground=C['red'],
            activeforeground=C['white'],
            font=FONT_BODY,
    )
        self.user_combo.pack(fill= 'x', pady=(0, 10))
    
    #_______ campo de la contraseña___________
    
        tk.Label(
            card, text='Contraseña',
            font=FONT_SMALL, bg=C['card'],
            fg=C['text_dim'], anchor='w'
    ).pack(fill = 'x', pady=(0, 4))
        
        self.pass_var = tk.StringVar()
        self.pass_entry = tk.Entry(
            card, textvariable=self.pass_var,
            show='*', 
            bg=C['card'], 
            fg=C['text'],
            insertbackground=C['text'],  #color del cursor
            relief='flat', font=FONT_BODY, bd=0,
            width=30,
            highlightthickness=1,
            highlightbackground=C['border'],
            highlightcolor=C['red']
    )
        
        self.pass_entry.pack(fill='x', ipady=6, pady=(0, 4))
        
    #  Mensaje de error
        
        self.error_var = tk.StringVar()
        self.error_label = tk.Label(
            card, textvariable=self.error_var,
            font=FONT_SMALL, bg=C['card'], fg= '#EF4444'
        )
        
        self.error_label.pack(pady=(0, 10))
        
    # Botón de login
        self.btn_login = tk.Button(
            card, text='Iniciar Sesión',
            font=FONT_BODY, bg=C['red'], fg=C['white'],
            activebackground= '#AA1515', 
            activeforeground=C['white'],
            relief = 'flat', cursor='hand2',
            width = 30, pady = 8
    )
        
        self.btn_login.pack(pady=(4, 12))
    
    # FOOTER
        tk.Label(
            card,
            text=get_footer(),
            font=FONT_SMALL,
            bg=C['card'],
            fg=C['text_muted']
        ).pack()
    
    #__________LOGO ANIMADO____________
    
    def _animate(self):
        self._draw_logo()
        self.angle += 0.008                 #velocidad lenta y fluida
        self.root.after(16, self._animate)  #aprox 60 fps
    
    def _draw_logo(self):
        self.canvas.delete('all')
        
        cx, cy = 110, 88
        rx_out, ry_out = 104, 76        #radio externo = trazos verdes
        rx_red, ry_red = 88, 62         #radio ovalo rojo
        rx_brd, ry_brd = 84, 58         #radio borde blanco interior
        
    #__________ANIMACION TRAZOS VERDES____________
    
    #longitud del rastro en radianes
        
        trail_length = math.pi * 1.3
        trail_steps = 120           # aumentar el numero para que el rastro sea mas suave
        
    # dibujar los trazos
    
        for offset in [0, math.pi]:
         self._draw_comet(
            cx, cy,
            rx_out, ry_out,
            self.angle + offset,
            trail_length,
            trail_steps
        )
                
    #__________OVALO ROJO ____________
    
        self.canvas.create_oval(
            cx - rx_red, cy - ry_red,
            cx + rx_red, cy + ry_red,
            fill = C['red'], outline = ''
        )
    # Borde blanco del texto
    
        for dx, dy in [(-2,0), (2,0), (0,-2), (0,2),
                       (-1,-1), (1,-1), (-1,1), (1,1)]:
            self.canvas.create_text(
                cx + dx, cy + 3 +dy,
                text='Hiper',
                font=('Arial Black', 36, 'bold italic'),
                fill=C['white'],
            ) 
     #________TEXTO HIPER EN EL CENTRO___________
    
        self.canvas.create_text(
            cx, cy + 3,  
            text='Hiper',
            font=('Arial Black', 36, 'bold italic'),
            fill = C ['green']
            )
    
    #__________BORDE BLANCO INTERNO____________
    
        self.canvas.create_oval(
            cx - rx_brd, cy - ry_brd,
            cx + rx_brd, cy + ry_brd,
            fill= '', outline=C['white'], width=4
    )
        

    
    def _draw_comet(self, cx, cy, rx, ry, tip_angle,    #dibuja el cometa con su rastro
                    trail_length, steps):
        # genera puntos del rastro hacia atras desde la punta
        trail_points = []
        
        for i in range (steps + 1):         # t=0 es la punta, t= 1 es el final del rastro
            t = i / steps
            a = tip_angle - t * trail_length * t
            x = cx + rx * math.cos(a)
            y = cy + ry * math.sin(a)
            trail_points.append((x, y, t))
        
        #dibuja el cometa y su rastro
        
        for i in range (len(trail_points) - 1):
            x0, y0, t0 = trail_points[i]
            x1, y1, t1 = trail_points[i + 1]
            
            alpha = (1.0 - t0) ** 0.02                  # opacidad decreciente
            width =  max(1, int(8 * (1.0 - t0)))        # grosor decreciente
            
            color = self._alpha_color(C['green'], alpha)
            self.canvas.create_line(
                x0, y0, x1, y1,
                fill=color, width=width,
                capstyle='round', joinstyle='round'
            )
            
        # punta del cometa - punto brillante
        tip_x = cx + rx * math.cos(tip_angle)
        tip_y = cy + ry * math.sin(tip_angle)
        
        # glow externo
        for glow_r, glow_alpha in [(9, 0.15), (6, 0.3), (4, 0.6)]:
            glow_color = self._alpha_color(C['green'], glow_alpha)
            self.canvas.create_oval(
                tip_x - glow_r, tip_y - glow_r,
                tip_x + glow_r, tip_y + glow_r,
                fill=glow_color, outline=''
            )
        # Núcleo brillante en la punta 
        self.canvas.create_oval(
            tip_x - 3, tip_y - 3,
            tip_x + 3, tip_y + 3,
            fill=C['green'], outline=C['white'], width=1    
        )
        
        # particulas alrededor de la punta
        self._draw_particles(tip_x, tip_y)
        # punta de la flecha
        self._draw_arrow(cx, cy, rx, ry, tip_angle)

    def _draw_particles (self, tip_x, tip_y):       # dibuja las particulas alrededor de la punta
        import random
        particle_data = [
            (6, -4, 0.5), (-5,  3, 0.4),
            (8,  2, 0.3), (-3, -6, 0.35),
            (4, 7, 0.25)
        ]
        
        for dx, dy, alpha in particle_data:
            px = tip_x + dx
            py = tip_y + dy
            color = self._alpha_color(C['green'], alpha)
            r = 1.5
            self.canvas.create_oval(
                px - r, py - r,
                px + r, py + r,
                fill = color, outline= ''
                )
    def _draw_arrow(self, cx, cy, rx, ry, angle):       #dibuja la punta de la flecha
        tx = -rx * math.sin(angle)
        ty = ry * math.cos(angle)
        length = math.sqrt(tx * tx + ty * ty)
        ux, uy = tx / length, ty / length               # Vector unitario
        px, py = -uy, ux                                # Vector Perpendicular
        
    # posicion de la punta
    
        base_x = cx + rx * math.cos(angle)
        base_y = cy + ry * math.sin(angle)
        tip_x= base_x + ux * 14
        tip_y= base_y + uy * 14
        
        self.canvas.create_polygon(
            tip_x, tip_y,
            base_x + px*6, base_y + py*6,
            base_x - px*6, base_y - py*6,
            fill=C['green'], outline=''
        )
            
    def _alpha_color(self, hex_color, alpha):
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        bg_r = int(C['card'][1:3], 16)
        bg_g = int(C['card'][3:5], 16)
        bg_b = int(C['card'][5:7], 16)
        fr = int(bg_r + (r - bg_r) * alpha)
        fg = int(bg_g + (g - bg_g) * alpha)
        fb = int(bg_b + (b - bg_b) * alpha)
        return f'#{fr:02x}{fg:02x}{fb:02x}'
    
            