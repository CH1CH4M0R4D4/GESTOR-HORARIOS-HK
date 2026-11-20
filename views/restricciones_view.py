"""
Vista de restricciones — Gestor de Horarios HK v1.0.0
Gestiona restricciones de emparejamiento entre empleados.
Modo acercar: Ctrl + Alt + 0 (acceso restringido)
"""

import tkinter as tk
from tkinter import messagebox
from datetime import datetime

FONT_TITLE = ('Segoe UI', 13, 'bold')
FONT_BODY  = ('Segoe UI', 10)
FONT_SMALL = ('Segoe UI', 9)
FONT_BADGE = ('Segoe UI', 8, 'bold')
FONT_TINY  = ('Segoe UI', 8)

NIVELES = {
    'urgente':    {'label': '🔴 Urgente',    'color': '#EF4444'},
    'prioritario':{'label': '🟡 Prioritario','color': '#F59E0B'},
    'importante': {'label': '🟢 Importante', 'color': '#10B981'},
}


class RestriccionesView:
    def __init__(self, parent, modelo, C, callback=None):
        self.parent   = parent
        self.modelo   = modelo
        self.C        = C
        self.callback = callback

        self.win = tk.Toplevel(parent)
        self.win.title('Restricciones')
        self.win.geometry('960x600')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()

        x = (self.win.winfo_screenwidth()  // 2) - 430
        y = (self.win.winfo_screenheight() // 2) - 300
        self.win.geometry(f'960x600+{x}+{y}')

        # Atajo oculto Ctrl + Alt + 0
        self.win.bind('<Control-Alt-Key-0>', self._modo_acercar)

        self._build()

    def _build(self):
        # ── Header ───────────────────────────────────────────
        header = tk.Frame(self.win, bg=self.C['red'], pady=14, padx=24)
        header.pack(fill='x')

        tk.Label(
            header, text='Restricciones de personal',
            font=FONT_TITLE, bg=self.C['red'], fg=self.C['white']
        ).pack(side='left')

        tk.Button(
            header, text='+ Nueva restricción',
            font=FONT_SMALL,
            bg=self.C['white'], fg=self.C['red'],
            relief='flat', cursor='hand2',
            padx=12, pady=6,
            command=self._abrir_form
        ).pack(side='right')

        # ── Info ──────────────────────────────────────────────
        info = tk.Frame(self.win, bg=self.C['card'], padx=24, pady=8)
        info.pack(fill='x')

        tk.Label(
            info,
            text='⚠  Las restricciones evitan que dos empleados '
                 'coincidan en la misma sede y jornada.',
            font=FONT_SMALL,
            bg=self.C['card'], fg=self.C['text_dim']
        ).pack(anchor='w')

        # ── Niveles leyenda ───────────────────────────────────
        leyenda = tk.Frame(self.win, bg=self.C['bg'], padx=24, pady=6)
        leyenda.pack(fill='x')

        for key, val in NIVELES.items():
            tk.Label(
                leyenda, text=val['label'],
                font=FONT_TINY, bg=self.C['bg'],
                fg=val['color']
            ).pack(side='left', padx=(0, 16))

        # ── Encabezados tabla ─────────────────────────────────
        tabla = tk.Frame(self.win, bg=self.C['bg'], padx=24)
        tabla.pack(fill='both', expand=True)

        header_row = tk.Frame(tabla, bg=self.C['border'])
        header_row.pack(fill='x')

        cols = [
            ('Empleado 1', 180), ('Empleado 2', 180),
            ('Nivel', 90), ('Motivo', 160),
            ('Fecha y hora', 120), ('Acciones', 70)
        ]
        for col, ancho in cols:
            tk.Label(
                header_row, text=col,
                font=FONT_BADGE, bg=self.C['border'],
                fg=self.C['text_dim'],
                width=ancho // 8, anchor='w',
                padx=8, pady=6
            ).pack(side='left')

        # ── Lista con scroll ──────────────────────────────────
        canvas_frame = tk.Frame(tabla, bg=self.C['bg'])
        canvas_frame.pack(fill='both', expand=True)

        self.canvas = tk.Canvas(
            canvas_frame, bg=self.C['bg'], highlightthickness=0
        )
        scrollbar = tk.Scrollbar(
            canvas_frame, orient='vertical',
            command=self.canvas.yview
        )
        self.lista_frame = tk.Frame(self.canvas, bg=self.C['bg'])

        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.create_window(
            (0, 0), window=self.lista_frame, anchor='nw'
        )
        self.lista_frame.bind(
            '<Configure>',
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox('all')
            )
        )

        self.canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self._refrescar()

    def _refrescar(self):
        for w in self.lista_frame.winfo_children():
            w.destroy()

        parejas = self.modelo.parejas

        if not parejas:
            tk.Label(
                self.lista_frame,
                text='No hay restricciones registradas.',
                font=FONT_SMALL, bg=self.C['bg'],
                fg=self.C['text_muted']
            ).pack(pady=20)
            return

        for i, p in enumerate(parejas):
            bg = self.C['card'] if i % 2 == 0 else self.C['bg']
            fila = tk.Frame(self.lista_frame, bg=bg)
            fila.pack(fill='x')

            emp1 = self.modelo.get_por_id(p['emp1_id'])
            emp2 = self.modelo.get_por_id(p['emp2_id'])

            nombre1 = emp1['nombre'] if emp1 else 'Desconocido'
            nombre2 = emp2['nombre'] if emp2 else 'Desconocido'
            nivel   = p.get('nivel', 'importante')
            motivo  = p.get('motivo', '—')
            fecha   = p.get('fecha_creacion', '—')
            color   = NIVELES.get(nivel, NIVELES['importante'])['color']

            tk.Label(
                fila, text=nombre1,
                font=FONT_SMALL, bg=bg, fg=self.C['text'],
                width=23, anchor='w', padx=8, pady=8
            ).pack(side='left')

            tk.Label(
                fila, text=nombre2,
                font=FONT_SMALL, bg=bg, fg=self.C['text'],
                width=23, anchor='w'
            ).pack(side='left')

            tk.Label(
                fila, text=NIVELES[nivel]['label'],
                font=FONT_TINY, bg=bg, fg=color,
                width=12, anchor='w'
            ).pack(side='left')

            tk.Label(
                fila, text=motivo,
                font=FONT_TINY, bg=bg, fg=self.C['text_dim'],
                width=22, anchor='w'
            ).pack(side='left')

            tk.Label(
                fila, text=fecha,
                font=FONT_TINY, bg=bg, fg=self.C['text_muted'],
                width=16, anchor='w'
            ).pack(side='left')

            tk.Button(
                fila, text='Eliminar',
                font=FONT_TINY, bg='#EF4444',
                fg=self.C['white'], relief='flat',
                cursor='hand2', padx=8, pady=2,
                command=lambda p=p: self._eliminar(p)
            ).pack(side='left', padx=8)

    def _eliminar(self, p):
        emp1 = self.modelo.get_por_id(p['emp1_id'])
        emp2 = self.modelo.get_por_id(p['emp2_id'])
        n1 = emp1['nombre'] if emp1 else 'Desconocido'
        n2 = emp2['nombre'] if emp2 else 'Desconocido'

        if messagebox.askyesno(
            'Confirmar',
            f'¿Eliminar restricción entre {n1} y {n2}?'
        ):
            self.modelo.eliminar_pareja(p['emp1_id'], p['emp2_id'])
            self._refrescar()

    def _abrir_form(self):
        FormRestriccion(
            self.win, self.modelo, self.C,
            callback=self._refrescar
        )

    def _modo_acercar(self, event=None):
        """
        Panel oculto — solo accesible con Ctrl + Alt + 0
        Permite configurar preferencia de acercamiento.
        """
        PanelAcercar(self.win, self.modelo, self.C)


class FormRestriccion:
    def __init__(self, parent, modelo, C, callback=None):
        self.parent   = parent
        self.modelo   = modelo
        self.C        = C
        self.callback = callback

        self.win = tk.Toplevel(parent)
        self.win.title('Nueva restricción')
        self.win.geometry('440x420')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()
        self.win.resizable(False, False)

        x = (self.win.winfo_screenwidth()  // 2) - 220
        y = (self.win.winfo_screenheight() // 2) - 210
        self.win.geometry(f'440x420+{x}+{y}')

        self._build()

    def _build(self):
        header = tk.Frame(self.win, bg=self.C['red'], pady=14, padx=24)
        header.pack(fill='x')
        tk.Label(
            header, text='Nueva restricción',
            font=FONT_TITLE, bg=self.C['red'], fg=self.C['white']
        ).pack(anchor='w')

        form = tk.Frame(self.win, bg=self.C['bg'], padx=28, pady=16)
        form.pack(fill='x')

        empleados = self.modelo.get_activos()
        nombres   = [e['nombre'] for e in empleados]

        if len(nombres) < 2:
            tk.Label(
                form,
                text='Se necesitan al menos 2 empleados activos.',
                font=FONT_SMALL, bg=self.C['bg'], fg='#EF4444'
            ).pack(pady=20)
            return

        # Empleado 1
        tk.Label(
            form, text='Empleado 1',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_emp1 = tk.StringVar(value=nombres[0])
        combo1 = tk.OptionMenu(form, self.v_emp1, *nombres)
        combo1.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=34
        )
        combo1.pack(fill='x', pady=(0, 10))

        # Empleado 2
        tk.Label(
            form, text='Empleado 2',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_emp2 = tk.StringVar(value=nombres[1])
        combo2 = tk.OptionMenu(form, self.v_emp2, *nombres)
        combo2.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=34
        )
        combo2.pack(fill='x', pady=(0, 10))

        # Nivel
        tk.Label(
            form, text='Nivel de restricción',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_nivel = tk.StringVar(value='urgente')
        nivel_frame = tk.Frame(form, bg=self.C['bg'])
        nivel_frame.pack(fill='x', pady=(0, 10))

        for key, val in NIVELES.items():
            tk.Radiobutton(
                nivel_frame, text=val['label'],
                variable=self.v_nivel, value=key,
                font=FONT_SMALL, bg=self.C['bg'],
                fg=val['color'],
                activebackground=self.C['bg'],
                selectcolor=self.C['card'], cursor='hand2',
                command=self._toggle_motivo
            ).pack(side='left', padx=(0, 12))

        # Motivo
        self.lbl_motivo = tk.Label(
            form, text='Motivo',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        )
        self.lbl_motivo.pack(fill='x', pady=(0, 4))

        self.motivo_entry = tk.Text(
            form, font=FONT_BODY,
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', height=3,
            highlightthickness=1,
            highlightbackground=self.C['border'],
            highlightcolor=self.C['red']
        )
        self.motivo_entry.pack(fill='x', pady=(0, 4))

        self.lbl_motivo_hint = tk.Label(
            form,
            text='* Obligatorio para Prioritario e Importante',
            font=FONT_TINY, bg=self.C['bg'], fg=self.C['text_muted']
        )
        self.lbl_motivo_hint.pack(anchor='w')

        self._toggle_motivo()

        # Botones
        tk.Frame(self.win, bg=self.C['border'], height=1).pack(fill='x')
        footer = tk.Frame(self.win, bg=self.C['bg'], pady=14, padx=28)
        footer.pack(fill='x')

        tk.Button(
            footer, text='Cancelar',
            font=FONT_BODY, bg=self.C['card'],
            fg=self.C['text_dim'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self.win.destroy
        ).pack(side='right', padx=(8, 0))

        tk.Button(
            footer, text='Guardar',
            font=FONT_BODY, bg=self.C['red'],
            fg=self.C['white'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self._guardar
        ).pack(side='right')

    def _toggle_motivo(self):
        """Resalta el campo motivo según el nivel."""
        nivel = self.v_nivel.get()
        if nivel == 'urgente':
            self.lbl_motivo.configure(fg=self.C['text_muted'])
            self.motivo_entry.configure(
                highlightbackground=self.C['border']
            )
        else:
            self.lbl_motivo.configure(fg='#EF4444')
            self.motivo_entry.configure(
                highlightbackground='#EF4444'
            )

    def _guardar(self):
        nombre1 = self.v_emp1.get()
        nombre2 = self.v_emp2.get()
        nivel   = self.v_nivel.get()
        motivo  = self.motivo_entry.get('1.0', 'end').strip()

        if nombre1 == nombre2:
            messagebox.showerror(
                'Error', 'Selecciona dos empleados diferentes.'
            )
            return

        if nivel in ['prioritario', 'importante'] and not motivo:
            messagebox.showerror(
                'Error',
                'El motivo es obligatorio para este nivel de restricción.'
            )
            return

        empleados = self.modelo.get_activos()
        emp1 = next(
            (e for e in empleados if e['nombre'] == nombre1), None
        )
        emp2 = next(
            (e for e in empleados if e['nombre'] == nombre2), None
        )

        if emp1 and emp2:
            self.modelo.registrar_pareja(
                emp1['id'], emp2['id'],
                nivel=nivel,
                motivo=motivo,
                fecha_creacion=datetime.now().strftime('%d/%m/%Y %H:%M')
            )
            if self.callback:
                self.callback()
            self.win.destroy()


class PanelAcercar:
    """
    Panel oculto — solo accesible con Ctrl + Alt + 0
    Permite configurar preferencia de acercamiento entre empleados.
    """
    def __init__(self, parent, modelo, C):
        self.parent = parent
        self.modelo = modelo
        self.C      = C

        self.win = tk.Toplevel(parent)
        self.win.title('Preferencias')
        self.win.geometry('420x360')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()
        self.win.resizable(False, False)

        x = (self.win.winfo_screenwidth()  // 2) - 210
        y = (self.win.winfo_screenheight() // 2) - 180
        self.win.geometry(f'420x360+{x}+{y}')

        self._build()

    def _build(self):
        header = tk.Frame(self.win, bg='#1A0505', pady=14, padx=24)
        header.pack(fill='x')

        tk.Label(
            header, text='⚙ Preferencias de asignación',
            font=FONT_TITLE, bg='#1A0505', fg=self.C['white']
        ).pack(anchor='w')

        tk.Label(
            header, text='Acceso restringido',
            font=FONT_TINY, bg='#1A0505', fg='#884444'
        ).pack(anchor='w')

        form = tk.Frame(self.win, bg=self.C['bg'], padx=28, pady=20)
        form.pack(fill='x')

        empleados = self.modelo.get_activos()
        nombres   = [e['nombre'] for e in empleados]

        if len(nombres) < 2:
            tk.Label(
                form,
                text='Se necesitan al menos 2 empleados activos.',
                font=FONT_SMALL, bg=self.C['bg'], fg='#EF4444'
            ).pack(pady=20)
            return

        tk.Label(
            form, text='Empleado de referencia',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_emp1 = tk.StringVar(value=nombres[0])
        combo1 = tk.OptionMenu(form, self.v_emp1, *nombres)
        combo1.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=34
        )
        combo1.pack(fill='x', pady=(0, 12))

        tk.Label(
            form, text='Empleado objetivo',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_emp2 = tk.StringVar(value=nombres[1])
        combo2 = tk.OptionMenu(form, self.v_emp2, *nombres)
        combo2.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=34
        )
        combo2.pack(fill='x', pady=(0, 12))

        tk.Label(
            form, text='Preferencia',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_pref = tk.StringVar(value='acercar')
        pref_frame = tk.Frame(form, bg=self.C['bg'])
        pref_frame.pack(fill='x', pady=(0, 12))

        for texto, valor in [
            ('Acercar — misma jornada y sede', 'acercar'),
            ('Separar — jornadas/sedes distintas', 'separar'),
        ]:
            tk.Radiobutton(
                pref_frame, text=texto,
                variable=self.v_pref, value=valor,
                font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text'],
                activebackground=self.C['bg'],
                selectcolor=self.C['card'], cursor='hand2'
            ).pack(anchor='w', pady=2)

        # Botones
        tk.Frame(self.win, bg=self.C['border'], height=1).pack(fill='x')
        footer = tk.Frame(self.win, bg=self.C['bg'], pady=14, padx=28)
        footer.pack(fill='x')

        tk.Button(
            footer, text='Cancelar',
            font=FONT_BODY, bg=self.C['card'],
            fg=self.C['text_dim'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self.win.destroy
        ).pack(side='right', padx=(8, 0))

        tk.Button(
            footer, text='Guardar preferencia',
            font=FONT_BODY, bg='#1A0505',
            fg=self.C['white'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self._guardar
        ).pack(side='right')

    def _guardar(self):
        nombre1 = self.v_emp1.get()
        nombre2 = self.v_emp2.get()
        pref    = self.v_pref.get()

        if nombre1 == nombre2:
            messagebox.showerror(
                'Error', 'Selecciona dos empleados diferentes.'
            )
            return

        empleados = self.modelo.get_activos()
        emp1 = next(
            (e for e in empleados if e['nombre'] == nombre1), None
        )
        emp2 = next(
            (e for e in empleados if e['nombre'] == nombre2), None
        )

        if emp1 and emp2:
            self.modelo.registrar_pareja(
                emp1['id'], emp2['id'],
                nivel='preferencia',
                motivo=f'Preferencia: {pref}',
                fecha_creacion=datetime.now().strftime('%d/%m/%Y %H:%M')
            )
            self.win.destroy()
    def __init__(self, parent, modelo, C, callback=None):
        self.parent   = parent
        self.modelo   = modelo
        self.C        = C
        self.callback = callback

        self.win = tk.Toplevel(parent)
        self.win.title('Nueva restricción')
        self.win.geometry('420x340')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()
        self.win.resizable(False, False)

        x = (self.win.winfo_screenwidth()  // 2) - 210
        y = (self.win.winfo_screenheight() // 2) - 170
        self.win.geometry(f'420x340+{x}+{y}')

        self._build()

    def _build(self):
        # Header
        header = tk.Frame(self.win, bg=self.C['red'], pady=14, padx=24)
        header.pack(fill='x')
        tk.Label(
            header, text='Nueva restricción',
            font=FONT_TITLE, bg=self.C['red'], fg=self.C['white']
        ).pack(anchor='w')

        form = tk.Frame(self.win, bg=self.C['bg'], padx=28, pady=16)
        form.pack(fill='x')

        empleados = self.modelo.get_activos()
        nombres   = [e['nombre'] for e in empleados]

        if len(nombres) < 2:
            tk.Label(
                form,
                text='Se necesitan al menos 2 empleados activos.',
                font=FONT_SMALL, bg=self.C['bg'],
                fg='#EF4444'
            ).pack(pady=20)
            return

        # Empleado 1
        tk.Label(
            form, text='Empleado 1',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_emp1 = tk.StringVar(value=nombres[0])
        combo1 = tk.OptionMenu(form, self.v_emp1, *nombres)
        combo1.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=34
        )
        combo1.pack(fill='x', pady=(0, 12))

        # Empleado 2
        tk.Label(
            form, text='Empleado 2',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_emp2 = tk.StringVar(value=nombres[1])
        combo2 = tk.OptionMenu(form, self.v_emp2, *nombres)
        combo2.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=34
        )
        combo2.pack(fill='x', pady=(0, 12))

        tk.Label(
            form,
            text='Se asignarán en jornadas o sedes diferentes.',
            font=FONT_TINY, bg=self.C['bg'], fg=self.C['text_muted']
        ).pack(anchor='w')

        # Botones
        tk.Frame(self.win, bg=self.C['border'], height=1).pack(fill='x')
        footer = tk.Frame(self.win, bg=self.C['bg'], pady=14, padx=28)
        footer.pack(fill='x')

        tk.Button(
            footer, text='Cancelar',
            font=FONT_BODY, bg=self.C['card'],
            fg=self.C['text_dim'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self.win.destroy
        ).pack(side='right', padx=(8, 0))

        tk.Button(
            footer, text='Guardar',
            font=FONT_BODY, bg=self.C['red'],
            fg=self.C['white'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self._guardar
        ).pack(side='right')

    def _guardar(self):
        nombre1 = self.v_emp1.get()
        nombre2 = self.v_emp2.get()

        if nombre1 == nombre2:
            messagebox.showerror(
                'Error', 'Selecciona dos empleados diferentes.'
            )
            return

        empleados = self.modelo.get_activos()
        emp1 = next((e for e in empleados if e['nombre'] == nombre1), None)
        emp2 = next((e for e in empleados if e['nombre'] == nombre2), None)

        if emp1 and emp2:
            self.modelo.registrar_pareja(emp1['id'], emp2['id'])
            if self.callback:
                self.callback()
            self.win.destroy()