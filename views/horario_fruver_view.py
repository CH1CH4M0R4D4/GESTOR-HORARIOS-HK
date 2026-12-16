"""
Vista del horario de Fruver — Gestor de Horarios HK v1.0.0
Muestra el calendario semanal con jornadas por empleado
y el balance de equidad.
"""

import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta, date

FONT_TITLE  = ('Segoe UI', 13, 'bold')
FONT_HEADER = ('Segoe UI', 10, 'bold')
FONT_BODY   = ('Segoe UI', 10)
FONT_SMALL  = ('Segoe UI', 9)
FONT_BADGE  = ('Segoe UI', 8, 'bold')
FONT_TINY   = ('Segoe UI', 8)

DIAS_ES = {
    0: 'Lun', 1: 'Mar', 2: 'Mié',
    3: 'Jue', 4: 'Vie', 5: 'Sáb', 6: 'Dom'
}

MESES_ES = {
    1:'Enero', 2:'Febrero', 3:'Marzo', 4:'Abril',
    5:'Mayo',  6:'Junio',   7:'Julio', 8:'Agosto',
    9:'Septiembre', 10:'Octubre', 11:'Noviembre', 12:'Diciembre'
}

# Colores por tipo de jornada
COLORES_JORNADA = {
    'M': {'bg': '#DBEAFE', 'fg': '#1D4ED8', 'label': 'M  6-2'},
    'T': {'bg': '#FEF3C7', 'fg': '#92400E', 'label': 'T  1-9'},
    'D': {'bg': '#E0E7FF', 'fg': '#3730A3', 'label': 'D  6-10/5-9'},
    'R': {'bg': '#F3F4F6', 'fg': '#6B7280', 'label': 'R  Descanso'},
}


class HorarioFruverView:
    def __init__(self, parent, horario_model, empleado_model, C,
             lunes_str=None, callback=None, periodo='semana'):
        self.parent         = parent
        self.horario_model  = horario_model
        self.empleado_model = empleado_model
        self.C              = C
        self.callback       = callback
        self.periodo = periodo

        # Semana actual por defecto
        hoy = date.today()
        lunes = hoy - timedelta(days=hoy.weekday())
        self.lunes_str  = lunes_str or lunes.strftime('%Y-%m-%d')
        self.semana_num = (hoy.day - 1) // 7 + 1
        self.horario    = {}

        self.win = tk.Toplevel(parent)
        self.win.title('Horario — Fruver')
        self.win.geometry('1100x640')
        self.win.configure(bg=C['bg'])
        self.win.grab_set()

        x = (self.win.winfo_screenwidth()  // 2) - 550
        y = (self.win.winfo_screenheight() // 2) - 320
        self.win.geometry(f'1100x640+{x}+{y}')

        self._build()
        self._generar()

    def _build(self):
        # ── Header ───────────────────────────────────────────
        header = tk.Frame(self.win, bg=self.C['red'], pady=12, padx=24)
        header.pack(fill='x')

        tk.Label(
            header, text='Horario — Frutas y Verduras',
            font=FONT_TITLE, bg=self.C['red'], fg=self.C['white']
        ).pack(side='left')

        # Navegación de semanas
        nav = tk.Frame(header, bg=self.C['red'])
        nav.pack(side='right')

        tk.Button(
            nav, text='◀',
            font=FONT_BODY, bg=self.C['white'],
            fg=self.C['red'], relief='flat',
            cursor='hand2', padx=8, pady=4,
            command=self._semana_anterior
        ).pack(side='left', padx=(0, 8))

        self.lbl_semana = tk.Label(
            nav, text='',
            font=FONT_SMALL, bg=self.C['red'], fg='#ffaaaa'
        )
        self.lbl_semana.pack(side='left', padx=8)

        tk.Button(
            nav, text='▶',
            font=FONT_BODY, bg=self.C['white'],
            fg=self.C['red'], relief='flat',
            cursor='hand2', padx=8, pady=4,
            command=self._semana_siguiente
        ).pack(side='left')

        # ── Leyenda ───────────────────────────────────────────
        leyenda = tk.Frame(self.win, bg=self.C['card'], padx=24, pady=6)
        leyenda.pack(fill='x')

        for key, val in COLORES_JORNADA.items():
            badge = tk.Label(
                leyenda, text=f' {key} ',
                font=FONT_BADGE, bg=val['bg'], fg=val['fg'],
                padx=6, pady=2
            )
            badge.pack(side='left', padx=(0, 4))
            tk.Label(
                leyenda, text=val['label'],
                font=FONT_TINY, bg=self.C['card'],
                fg=self.C['text_dim']
            ).pack(side='left', padx=(0, 16))

        # ── Área principal ─────────────────────────────────
        self.body = tk.Frame(self.win, bg=self.C['bg'], padx=16, pady=12)
        self.body.pack(fill='both', expand=True)

        # Frame izquierdo — calendario
        self.cal_frame = tk.Frame(self.body, bg=self.C['bg'])
        self.cal_frame.pack(side='left', fill='both', expand=True)

        # Frame derecho — equidad
        self.eq_frame = tk.Frame(
            self.body, bg=self.C['card'],
            width=200, padx=12, pady=12
        )
        self.eq_frame.pack(side='right', fill='y', padx=(12, 0))
        self.eq_frame.pack_propagate(False)

        tk.Label(
            self.eq_frame, text='Balance de jornadas',
            font=FONT_BADGE, bg=self.C['card'],
            fg=self.C['text_dim']
        ).pack(anchor='w', pady=(0, 8))

        self.eq_content = tk.Frame(self.eq_frame, bg=self.C['card'])
        self.eq_content.pack(fill='both', expand=True)

        # ── Botones footer ────────────────────────────────────
        footer = tk.Frame(self.win, bg=self.C['bg'], pady=10, padx=16)
        footer.pack(fill='x')

        tk.Button(
            footer, text='Cerrar',
            font=FONT_BODY, bg=self.C['card'],
            fg=self.C['text_dim'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self.win.destroy
        ).pack(side='right', padx=(8, 0))

        tk.Button(
            footer, text='💾 Guardar horario',
            font=FONT_BODY, bg=self.C['red'],
            fg=self.C['white'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self._guardar
        ).pack(side='right')

        tk.Button(
            footer, text='🔄 Regenerar',
            font=FONT_BODY, bg=self.C['card'],
            fg=self.C['text_dim'], relief='flat',
            cursor='hand2', padx=14, pady=6,
            command=self._generar
        ).pack(side='right', padx=(0, 8))

    def _actualizar_label_semana(self):
        lunes  = datetime.strptime(self.lunes_str, '%Y-%m-%d').date()
        domingo = lunes + timedelta(days=6)
        self.lbl_semana.configure(
            text=f"{lunes.day} {MESES_ES[lunes.month]} — "
                 f"{domingo.day} {MESES_ES[domingo.month]} {domingo.year}"
                 f"  (Semana {self.semana_num})"
        )

    def _semana_anterior(self):
        lunes = datetime.strptime(self.lunes_str, '%Y-%m-%d').date()
        lunes -= timedelta(weeks=1)
        self.lunes_str  = lunes.strftime('%Y-%m-%d')
        self.semana_num = max(1, self.semana_num - 1)
        self._generar()

    def _semana_siguiente(self):
        lunes = datetime.strptime(self.lunes_str, '%Y-%m-%d').date()
        lunes += timedelta(weeks=1)
        self.lunes_str  = lunes.strftime('%Y-%m-%d')
        self.semana_num = min(4, self.semana_num + 1)
        self._generar()

    def _generar(self):
        """Genera el horario y actualiza la vista."""
        # Obtener empleados de Fruver
        emp_centro = self.empleado_model.get_por_area_y_sede(
            'Fruver', 'Hiper Centro'
        )
        emp_principal = self.empleado_model.get_por_area_y_sede(
            'Fruver', 'Hiper Principal'
        )
    # Ordenar por nombre para consistencia
    
        emp_centro    = sorted(emp_centro,    key=lambda e: e.get('orden', 1))
        emp_principal = sorted(emp_principal, key=lambda e: e.get('orden', 1))

        print(f'Centro emp1: {emp_centro[0]["nombre"] if emp_centro else "—"}')
        print(f'Centro emp2: {emp_centro[1]["nombre"] if len(emp_centro)>1 else "—"}')
        print(f'Principal emp1: {emp_principal[0]["nombre"] if emp_principal else "—"}')
        print(f'Principal emp2: {emp_principal[1]["nombre"] if len(emp_principal)>1 else "—"}')

        if not emp_centro and not emp_principal:
            messagebox.showwarning(
                'Sin empleados',
                'No hay empleados activos en Fruver.\n'
                'Agrega empleados en el módulo de Personal.'
            )
            return

        # Generar horario
        self.horario = self.horario_model.generar_horario_fruver(
            empleados_centro=emp_centro[:2],
            empleados_principal=emp_principal[:2],
            lunes_str=self.lunes_str,
            semana_num=self.semana_num
        )

        # Validar
        errores = self.horario_model.validar_horario_fruver(self.horario)
        if errores:
            print('Advertencias:', errores)

        self._actualizar_label_semana()
        self._renderizar_calendario()
        self._renderizar_equidad()

    def _renderizar_calendario(self):
        """Dibuja la tabla del calendario semanal."""
        for w in self.cal_frame.winfo_children():
            w.destroy()

        lunes  = datetime.strptime(self.lunes_str, '%Y-%m-%d').date()
        dias   = [lunes + timedelta(days=i) for i in range(7)]
        hoy    = date.today()

        # Obtener todos los empleados en el horario
        empleados_en_horario = set()
        for fecha_data in self.horario.values():
            for nombre in fecha_data.keys():
                empleados_en_horario.add(nombre)

        if not empleados_en_horario:
            tk.Label(
                self.cal_frame,
                text='No hay empleados para mostrar.',
                font=FONT_SMALL, bg=self.C['bg'],
                fg=self.C['text_muted']
            ).pack(pady=20)
            return

        # Encabezado de días
        header_row = tk.Frame(self.cal_frame, bg=self.C['bg'])
        header_row.pack(fill='x')

        # Espacio para nombres
        tk.Label(
            header_row, text='Empleado',
            font=FONT_BADGE, bg=self.C['border'],
            fg=self.C['text_dim'],
            width=18, anchor='w', padx=8, pady=6
        ).pack(side='left')

        for dia in dias:
            es_hoy  = dia == hoy
            bg_dia  = self.C['red'] if es_hoy else self.C['border']
            fg_dia  = self.C['white'] if es_hoy else self.C['text_dim']
            tk.Label(
                header_row,
                text=f"{DIAS_ES[dia.weekday()]}\n{dia.day}/{dia.month}",
                font=FONT_TINY, bg=bg_dia, fg=fg_dia,
                width=10, anchor='center', pady=4
            ).pack(side='left', padx=1)

        # Filas por empleado
        sedes_orden = ['Centro', 'Principal']
        for sede in sedes_orden:
            # Separador de sede
            sep = tk.Frame(self.cal_frame, bg=self.C['border'], height=1)
            sep.pack(fill='x', pady=4)

            tk.Label(
                self.cal_frame,
                text=f'🏪  Hiper {sede}',
                font=FONT_BADGE, bg=self.C['bg'],
                fg=self.C['text_dim']
            ).pack(anchor='w', padx=8, pady=(0, 4))

            # Filtrar empleados de esta sede
            emps_sede = [
                n for n in empleados_en_horario
                if any(
                    self.horario.get(d.strftime('%Y-%m-%d'), {})
                    .get(n, {}).get('sede') == sede
                    for d in dias
                )
            ]

            for nombre in sorted(emps_sede):
                fila = tk.Frame(self.cal_frame, bg=self.C['bg'])
                fila.pack(fill='x', pady=1)

                tk.Label(
                    fila, text=nombre,
                    font=FONT_SMALL, bg=self.C['card'],
                    fg=self.C['text'],
                    width=18, anchor='w', padx=8, pady=6
                ).pack(side='left')

                for dia in dias:
                    fecha_str = dia.strftime('%Y-%m-%d')
                    datos     = self.horario.get(fecha_str, {}).get(nombre)

                    if datos:
                        j      = datos['jornada']
                        col    = COLORES_JORNADA.get(j, COLORES_JORNADA['R'])
                        es_fes = datos.get('festivo', False)
                        festivo_icon = '🗓' if es_fes else ''
                        texto = f'{festivo_icon}{j}'
                        cell   = tk.Label(
                            fila, text=texto,
                            font=FONT_BADGE,
                            bg=col['bg'], fg=col['fg'],
                            width=10, anchor='center', pady=6
                        )
                    else:
                        cell = tk.Label(
                            fila, text='—',
                            font=FONT_TINY,
                            bg=self.C['bg'],
                            fg=self.C['text_muted'],
                            width=10, anchor='center', pady=6
                        )
                    cell.pack(side='left', padx=1)

    def _renderizar_equidad(self):
        """Muestra el balance de jornadas por empleado."""
        for w in self.eq_content.winfo_children():
            w.destroy()

        equidad = self.horario_model.calcular_equidad_fruver(self.horario)
        #print(f'Equidad: {equidad}')

        if not equidad:
            tk.Label(
                self.eq_content,
                text='Sin datos',
                font=FONT_TINY, bg=self.C['card'],
                fg=self.C['text_muted']
            ).pack()
            return

        for nombre, datos in equidad.items():
            # Nombre del empleado
            tk.Label(
                self.eq_content,
                text=nombre,
                font=FONT_BADGE, bg=self.C['card'],
                fg=self.C['text'], anchor='w'
            ).pack(fill='x', pady=(8, 2))

            # Conteos por jornada
            for tipo in ['M', 'T', 'D', 'R']:
                col = COLORES_JORNADA[tipo]
                fila = tk.Frame(self.eq_content, bg=self.C['card'])
                fila.pack(fill='x', pady=1)

                tk.Label(
                    fila, text=f' {tipo} ',
                    font=FONT_TINY, bg=col['bg'], fg=col['fg'],
                    padx=4
                ).pack(side='left')

                tk.Label(
                    fila, text=f"{datos[tipo]} días",
                    font=FONT_TINY, bg=self.C['card'],
                    fg=self.C['text_dim']
                ).pack(side='left', padx=6)

            # Total horas
            tk.Label(
                self.eq_content,
                text=f"Total: {datos['horas_total']}h",
                font=FONT_TINY, bg=self.C['card'],
                fg=self.C['text_dim'], anchor='w'
            ).pack(fill='x', pady=(2, 0))

            tk.Frame(
                self.eq_content, bg=self.C['border'], height=1
            ).pack(fill='x', pady=4)

    def _guardar(self):
        """Guarda el horario generado en el modelo."""
        if not self.horario:
            messagebox.showwarning(
                'Aviso',
                'No hay horario generado.'
            )
            return

        try:
            horario_id = self.horario_model.crear_horario(
                area='Fruver',
                sede='Ambas',
                lunes_str=self.lunes_str,
                periodo=self.periodo,
                turnos=self.horario
            )
        except Exception as error:
            messagebox.showerror(
                'Error',
                f'No se pudo guardar el horario de Fruver:\n{error}'
            )
            return

        if not horario_id:
            messagebox.showerror(
                'Error',
                'No se pudo confirmar el guardado del horario.'
            )
            return

        if self.callback:
            self.callback()

        messagebox.showinfo(
            'Guardado',
            'Horario de Fruver guardado correctamente.'
        )
