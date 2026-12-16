"""
Vista para crear horarios — Gestor de Horarios HK v1.0.0
Detecta automáticamente la semana actual y permite
seleccionar el área y período a programar.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta, date

# ── Paleta heredada ───────────────────────────────────────────
C = {
    'bg':         '#F5F0F0',
    'card':       '#FFFFFF',
    'border':     '#F0D8D8',
    'red':        '#CC1C1C',
    'green':      '#2D8F2D',
    'white':      '#FFFFFF',
    'text':       '#1A0505',
    'text_dim':   '#993030',
    'text_muted': '#C08080',
}

FONT_TITLE  = ('Segoe UI', 13, 'bold')
FONT_BODY   = ('Segoe UI', 11)
FONT_SMALL  = ('Segoe UI', 9)
FONT_BADGE  = ('Segoe UI', 8, 'bold')
FONT_TINY   = ('Segoe UI', 8)

AREAS = [
    'Cajeros',
    'Prendas',
    'Carnicería',
    'Surtidores',
    'Cuarto Frío',
    'Fruver',
    'Bodega',
    'Supervisores',
    'Administración',
]

SEDES = ['Hiper Centro', 'Hiper Principal']

MESES_ES = {
    1:'Enero', 2:'Febrero', 3:'Marzo', 4:'Abril',
    5:'Mayo',  6:'Junio',   7:'Julio', 8:'Agosto',
    9:'Septiembre', 10:'Octubre', 11:'Noviembre', 12:'Diciembre'
}

class CrearHorarioView:
    def __init__(self, parent, horario_model, empleado_model, callback=None):
        self.parent         = parent
        self.horario_model  = horario_model
        self.empleado_model = empleado_model
        self.callback       = callback

        # Variables de selección
        self.area_var    = tk.StringVar(value=AREAS[0])
        self.sede_var    = tk.StringVar(value=SEDES[0])
        self.periodo_var = tk.StringVar(value='semana')
        self.semana_var  = tk.StringVar()

        # Semanas disponibles
        self.semanas_disponibles = []

        # Detectar semana actual automáticamente
        self._detectar_semana_actual()

        # Construir ventana
        self._build()

    def _detectar_semana_actual(self):
        """
        Detecta automáticamente la semana actual
        y genera las próximas 8 semanas disponibles.
        """
        hoy   = date.today()
        lunes = hoy - timedelta(days=hoy.weekday())

        self.semanas_disponibles = []
        for i in range(8):
            inicio = lunes + timedelta(weeks=i)
            fin    = inicio + timedelta(days=6)
            label  = (
                f"Semana {i+1 if i > 0 else 'actual'} — "
                f"{inicio.strftime('%d')} {MESES_ES[inicio.month]} "
                f"al {fin.strftime('%d')} {MESES_ES[fin.month]}"
                f" {fin.year}"
            )
            self.semanas_disponibles.append({
                'label':  label,
                'lunes':  inicio.strftime('%Y-%m-%d'),
                'inicio': inicio,
                'fin':    fin,
                'actual': i == 0,
            })

        # Seleccionar semana actual por defecto
        self.semana_var.set(self.semanas_disponibles[0]['label'])

    def _build(self):
        """Construye la ventana del diálogo."""
        self.win = tk.Toplevel(self.parent)
        self.win.title('Crear horario')
        self.win.geometry('520x560')
        self.win.resizable(False, False)
        self.win.configure(bg=C['bg'])
        self.win.grab_set()

        # Centrar ventana
        self.win.update_idletasks()
        x = (self.win.winfo_screenwidth()  // 2) - 260
        y = (self.win.winfo_screenheight() // 2) - 280
        self.win.geometry(f'520x560+{x}+{y}')

        self._build_header()
        self._build_form()
        self._build_footer()
        
    def _build_header(self):
        header = tk.Frame(self.win, bg=C['red'], pady=16, padx=24)
        header.pack(fill='x')

        hoy = date.today()

        DIAS_ES = {
            0:'Lunes', 1:'Martes', 2:'Miércoles', 3:'Jueves',
            4:'Viernes', 5:'Sábado', 6:'Domingo'
        }

        tk.Label(
            header,
            text=f"Hoy: {DIAS_ES[hoy.weekday()]} "
                 f"{hoy.day} de {MESES_ES[hoy.month]} {hoy.year}",
            font=FONT_SMALL,
            bg=C['red'], fg='#ffaaaa'
        ).pack(anchor='w', pady=(4, 0))

    def _build_form(self):
        """Formulario de selección."""
        form = tk.Frame(self.win, bg=C['bg'], padx=28, pady=20)
        form.pack(fill='both', expand=True)

        # ── Área ─────────────────────────────────────────────
        tk.Label(
            form, text='Área',
            font=FONT_BADGE, bg=C['bg'], fg=C['text_dim'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))

        area_frame = tk.Frame(form, bg=C['bg'])
        area_frame.pack(fill='x', pady=(0, 16))

        cols = 3
        for i, area in enumerate(AREAS):
            fila = i // cols
            col  = i % cols
            rb = tk.Radiobutton(
                area_frame,
                text=area,
                variable=self.area_var,
                value=area,
                font=FONT_SMALL,
                bg=C['bg'], fg=C['text'],
                activebackground=C['bg'],
                selectcolor=C['card'],
                cursor='hand2'
            )
            rb.grid(row=fila, column=col, sticky='w', padx=8, pady=3)

        # ── Sede ─────────────────────────────────────────────
        tk.Frame(form, bg=C['border'], height=1).pack(
            fill='x', pady=(0, 14)
        )
        tk.Label(
            form, text='Sede',
            font=FONT_BADGE, bg=C['bg'], fg=C['text_dim'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))

        sede_frame = tk.Frame(form, bg=C['bg'])
        sede_frame.pack(fill='x', pady=(0, 16))

        for sede in SEDES:
            tk.Radiobutton(
                sede_frame,
                text=sede,
                variable=self.sede_var,
                value=sede,
                font=FONT_SMALL,
                bg=C['bg'], fg=C['text'],
                activebackground=C['bg'],
                selectcolor=C['card'],
                cursor='hand2'
            ).pack(side='left', padx=(0, 24))

        # ── Período ───────────────────────────────────────────
        tk.Frame(form, bg=C['border'], height=1).pack(
            fill='x', pady=(0, 14)
        )
        tk.Label(
            form, text='Período',
            font=FONT_BADGE, bg=C['bg'], fg=C['text_dim'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))

        periodo_frame = tk.Frame(form, bg=C['bg'])
        periodo_frame.pack(fill='x', pady=(0, 16))

        for texto, valor in [('Por semana', 'semana'), ('Por mes', 'mes')]:
            tk.Radiobutton(
                periodo_frame,
                text=texto,
                variable=self.periodo_var,
                value=valor,
                font=FONT_SMALL,
                bg=C['bg'], fg=C['text'],
                activebackground=C['bg'],
                selectcolor=C['card'],
                cursor='hand2',
                command=self._on_periodo_cambio
            ).pack(side='left', padx=(0, 24))

        # ── Semana a crear ────────────────────────────────────
        tk.Frame(form, bg=C['border'], height=1).pack(
            fill='x', pady=(0, 14)
        )
        tk.Label(
            form, text='Semana a crear',
            font=FONT_BADGE, bg=C['bg'], fg=C['text_dim'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))

        self.semana_combo = tk.OptionMenu(
            form,
            self.semana_var,
            *[s['label'] for s in self.semanas_disponibles]
        )
        self.semana_combo.configure(
            bg=C['card'], fg=C['text'],
            activebackground=C['red'],
            activeforeground=C['white'],
            relief='flat', font=FONT_SMALL,
            width=44, bd=0
        )
        self.semana_combo['menu'].configure(
            bg=C['card'], fg=C['text'],
            activebackground=C['red'],
            activeforeground=C['white'],
            font=FONT_SMALL
        )
        self.semana_combo.pack(fill='x', pady=(0, 4))

        # Etiqueta de semana actual detectada
        self.lbl_semana_info = tk.Label(
            form,
            text='✓ Semana actual detectada automáticamente',
            font=FONT_TINY,
            bg=C['bg'], fg=C['green']
        )
        self.lbl_semana_info.pack(anchor='w')

    def _build_footer(self):
        """Botones de acción."""
        tk.Frame(self.win, bg=C['border'], height=1).pack(fill='x')

        footer = tk.Frame(self.win, bg=C['bg'], pady=16, padx=28)
        footer.pack(fill='x')

        tk.Button(
            footer,
            text='Cancelar',
            font=FONT_BODY,
            bg=C['card'], fg=C['text_dim'],
            activebackground=C['border'],
            relief='flat', cursor='hand2',
            padx=16, pady=6,
            command=self.win.destroy
        ).pack(side='right', padx=(8, 0))

        tk.Button(
            footer,
            text='Continuar →',
            font=FONT_BODY,
            bg=C['red'], fg=C['white'],
            activebackground='#AA1515',
            activeforeground=C['white'],
            relief='flat', cursor='hand2',
            padx=16, pady=6,
            command=self._confirmar
        ).pack(side='right')

    def _on_periodo_cambio(self):
        """Actualiza el label según el período seleccionado."""
        if self.periodo_var.get() == 'mes':
            self.lbl_semana_info.configure(
                text='Se creará el horario para el mes completo',
                fg=C['text_dim']
            )
        else:
            self.lbl_semana_info.configure(
                text='✓ Semana actual detectada automáticamente',
                fg=C['green']
            )

    def _confirmar(self):
        area = self.area_var.get()
        sede = self.sede_var.get()
        periodo = self.periodo_var.get()

        label_sel = self.semana_var.get()
        semana = next(
            (s for s in self.semanas_disponibles
             if s['label'] == label_sel),
            self.semanas_disponibles[0]
        )

        if area == 'Fruver':
            from views.horario_fruver_view import HorarioFruverView

            self.win.destroy()

            HorarioFruverView(
                self.parent,
                self.horario_model,
                self.empleado_model,
                {
                    'bg': '#F5F0F0',
                    'card': '#FFFFFF',
                    'border': '#F0D8D8',
                    'red': '#CC1C1C',
                    'green': '#2D8F2D',
                    'white': '#FFFFFF',
                    'text': '#1A0505',
                    'text_dim': '#993030',
                    'text_muted': '#C08080'
                },
                lunes_str=semana['lunes'],
                callback=self.callback,
                periodo=periodo
            )
            return

        self.horario_model.crear_horario(
            area=area,
            sede=sede,
            lunes_str=semana['lunes'],
            periodo=periodo
        )

        if self.callback:
            self.callback()

        self.win.destroy()
