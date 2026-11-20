"""
Vista de gestión de personal — Gestor de Horarios HK v1.0.0
"""

import tkinter as tk
from tkinter import messagebox
from models.empleado_model import EmpleadoModel, AREAS, SEDES, JORNADAS

C_LIGHT = {
    'bg': '#F5F0F0', 'card': '#FFFFFF', 'border': '#F0D8D8',
    'red': '#CC1C1C', 'green': '#2D8F2D', 'white': '#FFFFFF',
    'text': '#1A0505', 'text_dim': '#993030', 'text_muted': '#C08080',
}

FONT_TITLE  = ('Segoe UI', 13, 'bold')
FONT_HEADER = ('Segoe UI', 11, 'bold')
FONT_BODY   = ('Segoe UI', 10)
FONT_SMALL  = ('Segoe UI', 9)
FONT_BADGE  = ('Segoe UI', 8, 'bold')
FONT_TINY   = ('Segoe UI', 8)

ESTADOS = ['activo', 'vacaciones', 'reemplazado']


class PersonalView:
    def __init__(self, parent, modelo, C, callback=None):
        self.parent   = parent
        self.modelo   = modelo
        self.C        = C
        self.callback = callback
        self.win      = tk.Toplevel(parent)
        self.win.title('Gestión de Personal')
        self.win.geometry('900x600')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()

        # Centrar ventana
        self.win.update_idletasks()
        x = (self.win.winfo_screenwidth()  // 2) - 450
        y = (self.win.winfo_screenheight() // 2) - 300
        self.win.geometry(f'900x600+{x}+{y}')

        self._build()

    def _build(self):
        # ── Header ───────────────────────────────────────────
        header = tk.Frame(self.win, bg=self.C['red'], pady=14, padx=24)
        header.pack(fill='x')

        tk.Label(
            header, text='Gestión de Personal',
            font=FONT_TITLE, bg=self.C['red'], fg=self.C['white']
        ).pack(side='left')

        tk.Button(
            header, text='+ Agregar empleado',
            font=FONT_SMALL,
            bg=self.C['white'], fg=self.C['red'],
            relief='flat', cursor='hand2',
            padx=12, pady=6,
            command=self._abrir_form_agregar
        ).pack(side='right')

        # ── Filtros ───────────────────────────────────────────
        filtros = tk.Frame(self.win, bg=self.C['bg'], padx=24, pady=10)
        filtros.pack(fill='x')

        tk.Label(
            filtros, text='Área:',
            font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(side='left', padx=(0, 6))

        self.filtro_area = tk.StringVar(value='Todas')
        opciones_area = ['Todas'] + AREAS
        combo_area = tk.OptionMenu(
            filtros, self.filtro_area, *opciones_area,
            command=lambda _: self._refrescar_lista()
        )
        combo_area.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_SMALL, bd=0
        )
        combo_area.pack(side='left', padx=(0, 16))

        tk.Label(
            filtros, text='Sede:',
            font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(side='left', padx=(0, 6))

        self.filtro_sede = tk.StringVar(value='Todas')
        opciones_sede = ['Todas'] + SEDES
        combo_sede = tk.OptionMenu(
            filtros, self.filtro_sede, *opciones_sede,
            command=lambda _: self._refrescar_lista()
        )
        combo_sede.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_SMALL, bd=0
        )
        combo_sede.pack(side='left')

        # ── Tabla ─────────────────────────────────────────────
        tabla_frame = tk.Frame(self.win, bg=self.C['bg'], padx=24)
        tabla_frame.pack(fill='both', expand=True)

        # Encabezados
        cols = [
            ('Nombre', 220), ('Área', 130), ('Sede', 130),
            ('Jornada', 100), ('Estado', 100), ('Acciones', 120)
        ]
        header_row = tk.Frame(tabla_frame, bg=self.C['border'])
        header_row.pack(fill='x')

        for col, ancho in cols:
            tk.Label(
                header_row, text=col,
                font=FONT_BADGE, bg=self.C['border'],
                fg=self.C['text_dim'],
                width=ancho // 8, anchor='w',
                padx=8, pady=6
            ).pack(side='left')

        # Canvas con scroll
        canvas_frame = tk.Frame(tabla_frame, bg=self.C['bg'])
        canvas_frame.pack(fill='both', expand=True)

        self.canvas = tk.Canvas(
            canvas_frame, bg=self.C['bg'],
            highlightthickness=0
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

        self._refrescar_lista()

    def _refrescar_lista(self):
        """Refresca la lista de empleados según filtros."""
        for w in self.lista_frame.winfo_children():
            w.destroy()

        empleados = self.modelo.get_todos()

        # Aplicar filtros
        if self.filtro_area.get() != 'Todas':
            empleados = [
                e for e in empleados
                if e['area'] == self.filtro_area.get()
            ]
        if self.filtro_sede.get() != 'Todas':
            empleados = [
                e for e in empleados
                if e['sede'] == self.filtro_sede.get()
            ]

        if not empleados:
            tk.Label(
                self.lista_frame,
                text='No hay empleados registrados.',
                font=FONT_SMALL, bg=self.C['bg'],
                fg=self.C['text_muted']
            ).pack(pady=20)
            return

        colores_estado = {
            'activo':      '#E8F5E9',
            'vacaciones':  '#FFF8E1',
            'reemplazado': '#FDE8E8',
        }

        for i, emp in enumerate(empleados):
            bg = self.C['card'] if i % 2 == 0 else self.C['bg']
            fila = tk.Frame(self.lista_frame, bg=bg)
            fila.pack(fill='x')

            tk.Label(
                fila, text=emp['nombre'],
                font=FONT_BODY, bg=bg, fg=self.C['text'],
                width=28, anchor='w', padx=8, pady=8
            ).pack(side='left')

            tk.Label(
                fila, text=emp['area'],
                font=FONT_SMALL, bg=bg, fg=self.C['text_dim'],
                width=16, anchor='w'
            ).pack(side='left')

            tk.Label(
                fila, text=emp['sede'],
                font=FONT_SMALL, bg=bg, fg=self.C['text_dim'],
                width=16, anchor='w'
            ).pack(side='left')

            tk.Label(
                fila, text=emp['jornada'],
                font=FONT_SMALL, bg=bg, fg=self.C['text_dim'],
                width=12, anchor='w'
            ).pack(side='left')

            # Badge de estado
            estado_bg = colores_estado.get(emp['estado'], '#F5F0F0')
            tk.Label(
                fila, text=emp['estado'].capitalize(),
                font=FONT_TINY, bg=estado_bg,
                fg=self.C['text'], padx=6, pady=2
            ).pack(side='left', padx=4)

            # Acciones
            accs = tk.Frame(fila, bg=bg)
            accs.pack(side='left', padx=8)

            tk.Button(
                accs, text='Editar',
                font=FONT_TINY, bg=self.C['red'],
                fg=self.C['white'], relief='flat',
                cursor='hand2', padx=8, pady=2,
                command=lambda e=emp: self._abrir_form_editar(e)
            ).pack(side='left', padx=(0, 4))

            tk.Button(
                accs, text='Eliminar',
                font=FONT_TINY, bg='#EF4444',
                fg=self.C['white'], relief='flat',
                cursor='hand2', padx=8, pady=2,
                command=lambda e=emp: self._eliminar(e)
            ).pack(side='left')

    def _abrir_form_agregar(self):
        FormEmpleado(self.win, self.modelo, self.C,
                     callback=self._refrescar_lista)

    def _abrir_form_editar(self, emp):
        FormEmpleado(self.win, self.modelo, self.C,
                     empleado=emp, callback=self._refrescar_lista)

    def _eliminar(self, emp):
        if messagebox.askyesno(
            'Confirmar',
            f'¿Eliminar a {emp["nombre"]}?\nEsta acción no se puede deshacer.'
        ):
            self.modelo.eliminar_empleado(emp['id'])
            self._refrescar_lista()


class FormEmpleado:
    """Formulario para agregar o editar un empleado."""

    def __init__(self, parent, modelo, C, empleado=None, callback=None):
        self.parent   = parent
        self.modelo   = modelo
        self.C        = C
        self.empleado = empleado
        self.callback = callback

        self.win = tk.Toplevel(parent)
        self.win.title('Empleado')
        self.win.geometry('420x520')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()
        self.win.resizable(False, False)

        x = (self.win.winfo_screenwidth()  // 2) - 210
        y = (self.win.winfo_screenheight() // 2) - 200
        self.win.geometry(f'420x520+{x}+{y}')

        self._build()

    def _build(self):
        titulo = 'Editar empleado' if self.empleado else 'Nuevo empleado'

        # Header
        header = tk.Frame(self.win, bg=self.C['red'], pady=14, padx=24)
        header.pack(fill='x')
        tk.Label(
            header, text=titulo,
            font=FONT_TITLE, bg=self.C['red'], fg=self.C['white']
        ).pack(anchor='w')

        # Formulario
        form = tk.Frame(self.win, bg=self.C['bg'], padx=28, pady=12)
        form.pack(fill='x')

        # Nombre
        tk.Label(
            form, text='Nombre completo',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_nombre = tk.StringVar(
            value=self.empleado['nombre'] if self.empleado else ''
        )
        tk.Entry(
            form, textvariable=self.v_nombre,
            font=FONT_BODY, bg=self.C['card'], fg=self.C['text'],
            relief='flat', highlightthickness=1,
            highlightbackground=self.C['border'],
            highlightcolor=self.C['red']
        ).pack(fill='x', ipady=6, pady=(0, 8))

        # Área
        tk.Label(
            form, text='Área',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_area = tk.StringVar(
            value=self.empleado['area'] if self.empleado else AREAS[0]
        )
        combo_area = tk.OptionMenu(form, self.v_area, *AREAS)
        combo_area.configure(
            bg=self.C['card'], fg=self.C['text'],
            relief='flat', font=FONT_BODY, bd=0, width=30
        )
        combo_area.pack(fill='x', pady=(0, 8))

        # Sede
        tk.Label(
            form, text='Sede',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_sede = tk.StringVar(
            value=self.empleado['sede'] if self.empleado else SEDES[0]
        )
        sede_frame = tk.Frame(form, bg=self.C['bg'])
        sede_frame.pack(fill='x', pady=(0, 8))

        for sede in SEDES:
            tk.Radiobutton(
                sede_frame, text=sede,
                variable=self.v_sede, value=sede,
                font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text'],
                activebackground=self.C['bg'],
                selectcolor=self.C['card'], cursor='hand2'
            ).pack(side='left', padx=(0, 16))

        # Jornada
        tk.Label(
            form, text='Jornada',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_jornada = tk.StringVar(
            value=self.empleado['jornada'] if self.empleado else JORNADAS[0]
        )
        jornada_frame = tk.Frame(form, bg=self.C['bg'])
        jornada_frame.pack(fill='x', pady=(0, 8))
        
        # Orden dentro del área
        tk.Label(
            form, text='Orden en el área (1 = emp principal)',
            font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
        ).pack(fill='x', pady=(0, 4))

        self.v_orden = tk.StringVar(
            value=str(self.empleado.get('orden', 1)) if self.empleado else '1'
        )
        orden_frame = tk.Frame(form, bg=self.C['bg'])
        orden_frame.pack(fill='x', pady=(0, 8))

        for o in ['1', '2']:
            tk.Radiobutton(
                orden_frame, text=f'Posición {o}',
                variable=self.v_orden, value=o,
                font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text'],
                activebackground=self.C['bg'],
                selectcolor=self.C['card'], cursor='hand2'
            ).pack(side='left', padx=(0, 16))

        for j in JORNADAS:
            tk.Radiobutton(
                jornada_frame, text=j,
                variable=self.v_jornada, value=j,
                font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text'],
                activebackground=self.C['bg'],
                selectcolor=self.C['card'], cursor='hand2'
            ).pack(side='left', padx=(0, 16))

        # Estado (solo en edición)
        if self.empleado:
            tk.Label(
                form, text='Estado',
                font=FONT_BADGE, bg=self.C['bg'], fg=self.C['text_dim']
            ).pack(fill='x', pady=(0, 4))

            self.v_estado = tk.StringVar(value=self.empleado['estado'])
            estado_frame = tk.Frame(form, bg=self.C['bg'])
            estado_frame.pack(fill='x', pady=(0, 8))

            for est in ESTADOS:
                tk.Radiobutton(
                    estado_frame, text=est.capitalize(),
                    variable=self.v_estado, value=est,
                    font=FONT_SMALL, bg=self.C['bg'], fg=self.C['text'],
                    activebackground=self.C['bg'],
                    selectcolor=self.C['card'], cursor='hand2'
                ).pack(side='left', padx=(0, 8))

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
        nombre = self.v_nombre.get().strip()
        if not nombre:
            messagebox.showerror('Error', 'El nombre es obligatorio.')
            return

        # Verificar duplicado al agregar
        if not self.empleado:
            for emp in self.modelo.get_todos():
                if emp['nombre'].lower() == nombre.lower():
                    messagebox.showerror(
                        'Error',
                        f'Ya existe un empleado con el nombre "{nombre}".'
                    )
                    return
        
        if self.empleado:
            kwargs = {
                'nombre':  nombre,
                'area':    self.v_area.get(),
                'sede':    self.v_sede.get(),
                'jornada': self.v_jornada.get(),
                'estado':  self.v_estado.get(),
                'orden':   int(self.v_orden.get()),
            }
            self.modelo.actualizar_empleado(self.empleado['id'], **kwargs)
        else:
            self.modelo.agregar_empleado(
                nombre=nombre,
                area=self.v_area.get(),
                sede=self.v_sede.get(),
                jornada=self.v_jornada.get(),
                orden=int(self.v_orden.get()),
            )

        if self.callback:
            self.callback()
        self.win.destroy()