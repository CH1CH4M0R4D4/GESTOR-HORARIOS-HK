"""
Modelo de horarios — Gestor de Horarios HK v1.0.0
Gestiona la creación de horarios por área aplicando los patrones definidos para cada sección del supermercado.
Detectando automáticamente la semana y mes actual.
"""

import json
import os
from datetime import datetime, timedelta, date

# ── Rutas de datos ────────────────────────────────────────────
DATA_DIR  = os.path.join(os.path.dirname(__file__), '..', 'data')
DATA_FILE = os.path.join(DATA_DIR, 'horarios.json')

# ── Días de la semana en español ──────────────────────────────
DIAS_ES = {
    0: 'Lunes',
    1: 'Martes',
    2: 'Miércoles',
    3: 'Jueves',
    4: 'Viernes',
    5: 'Sábado',
    6: 'Domingo',
}

# ── Meses en español ──────────────────────────────────────────
MESES_ES = {
    1:  'Enero',    2:  'Febrero',  3:  'Marzo',
    4:  'Abril',    5:  'Mayo',     6:  'Junio',
    7:  'Julio',    8:  'Agosto',   9:  'Septiembre',
    10: 'Octubre',  11: 'Noviembre',12: 'Diciembre',
}

# ── Festivos Colombia 2026 ────────────────────────────────────
FESTIVOS_COLOMBIA_2026 = [
    '2026-01-01',  # Año Nuevo
    '2026-01-12',  # Reyes Magos
    '2026-03-23',  # San José
    '2026-04-02',  # Jueves Santo
    '2026-04-03',  # Viernes Santo
    '2026-05-01',  # Día del Trabajo
    '2026-05-18',  # Ascensión del Señor
    '2026-06-08',  # Corpus Christi
    '2026-06-15',  # Sagrado Corazón
    '2026-06-29',  # San Pedro y San Pablo
    '2026-07-20',  # Independencia
    '2026-08-07',  # Batalla de Boyacá
    '2026-08-17',  # Asunción de la Virgen
    '2026-10-12',  # Día de la Raza
    '2026-11-02',  # Todos los Santos
    '2026-11-16',  # Independencia de Cartagena
    '2026-12-08',  # Inmaculada Concepción
    '2026-12-25',  # Navidad
]

# ── Horarios por área ─────────────────────────────────────────
HORARIOS_AREA = {
    'Cajeros': {
        'Mañana': {'entrada': '06:00', 'salida': '14:00'},
        'Tarde':  {'entrada': '13:00', 'salida': '21:00'},
        'Partido':{'entrada': '06:00', 'salida': '10:00',
                   'entrada2':'14:00', 'salida2':'18:00'},
    },
    'Prendas': {
        'Mañana': {'entrada': '06:00', 'salida': '13:00'},
        'Tarde':  {'entrada': '13:00', 'salida': '21:00'},
        'Partido_fds': {'entrada': '08:00', 'salida': '13:00',
                        'entrada2':'15:00', 'salida2':'20:00'},
    },
    'Carnicería': {
        'Mañana': {'entrada': '06:00', 'salida': '14:00'},
        'Tarde':  {'entrada': '13:00', 'salida': '21:00'},
        'Apoyo_partido': {'entrada': '08:00', 'salida': '12:00',
                          'entrada2': '14:00', 'salida2': '18:00'},
    },
    'Surtidores': {
        'LMV': {'entrada': '08:00', 'salida': '12:00',
                'entrada2':'14:00', 'salida2':'18:00'},
        'MJS': {'entrada': '08:00', 'salida': '12:00',
                'entrada2':'17:00', 'salida2':'21:00'},
    },
    'Cuarto Frío': {
        'Mañana': {'entrada': '07:00', 'salida': '11:00'},
        'Tarde':  {'entrada': '15:00', 'salida': '20:00'},
    },
    'Fruver': {
        'LMV_D': {'entrada': '06:00', 'salida': '14:00'},
        'MJS':   {'entrada': '08:00', 'salida': '12:00',
                  'entrada2':'17:00', 'salida2':'21:00'},
    },
    'Bodega': {
        'Normal': {'entrada': '08:00', 'salida': '12:00',
                   'entrada2':'14:00', 'salida2':'18:00'},
    },
    'Supervisores': {
        'Mañana':  {'entrada': '06:00', 'salida': '14:00'},
        'Tarde':   {'entrada': '13:00', 'salida': '21:00'},
        'Doble_fds':{'entrada': '06:00', 'salida': '12:00',
                     'entrada2':'14:00', 'salida2':'21:00'},
    },
    'Administración': {
        'Normal':  {'entrada': '08:00', 'salida': '12:00',
                    'entrada2':'14:00', 'salida2':'18:00'},
    },
}

class HorarioModel:
    def __init__(self):
        self.horarios  = []
        self.eventos   = []
        self._asegurar_directorio()
        self._cargar()

    def _asegurar_directorio(self):
        os.makedirs(DATA_DIR, exist_ok=True)

    def _cargar(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.horarios = data.get('horarios', [])
                self.eventos  = data.get('eventos',  [])
            except Exception:
                self.horarios = []
                self.eventos  = []
        else:
            self.horarios = []
            self.eventos  = []
            self._guardar()

    def _guardar(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump({
                'horarios': self.horarios,
                'eventos':  self.eventos,
            }, f, ensure_ascii=False, indent=2)

    # ── Detección de semana y fecha ───────────────────────────

    def get_semana_actual(self):
        """
        Retorna el lunes de la semana actual como string
        en formato YYYY-MM-DD.
        """
        hoy = date.today()
        lunes = hoy - timedelta(days=hoy.weekday())
        return lunes.strftime('%Y-%m-%d')

    def get_info_semana_actual(self):
        """
        Retorna un diccionario con info completa
        de la semana actual.
        """
        hoy   = date.today()
        lunes = hoy - timedelta(days=hoy.weekday())
        domingo = lunes + timedelta(days=6)

        # Número de semana del mes
        semana_num = (hoy.day - 1) // 7 + 1

        return {
            'hoy':          hoy.strftime('%Y-%m-%d'),
            'lunes':        lunes.strftime('%Y-%m-%d'),
            'domingo':      domingo.strftime('%Y-%m-%d'),
            'semana_num':   semana_num,
            'mes':          MESES_ES[hoy.month],
            'anio':         hoy.year,
            'label':        f"{MESES_ES[hoy.month]} {hoy.year} · Semana {semana_num}",
            'es_festivo':   hoy.strftime('%Y-%m-%d') in FESTIVOS_COLOMBIA_2026,
        }

    def get_semanas_del_mes(self, anio, mes):
        """
        Retorna todas las semanas de un mes dado.
        Cada semana es una lista de 7 fechas (lunes a domingo).
        """
        primer_dia = date(anio, mes, 1)
        if mes == 12:
            ultimo_dia = date(anio + 1, 1, 1) - timedelta(days=1)
        else:
            ultimo_dia = date(anio, mes + 1, 1) - timedelta(days=1)

        semanas = []
        lunes = primer_dia - timedelta(days=primer_dia.weekday())

        while lunes <= ultimo_dia:
            semana = []
            for i in range(7):
                dia = lunes + timedelta(days=i)
                semana.append({
                    'fecha':      dia.strftime('%Y-%m-%d'),
                    'dia_nombre': DIAS_ES[dia.weekday()],
                    'dia_num':    dia.day,
                    'es_festivo': dia.strftime('%Y-%m-%d') in FESTIVOS_COLOMBIA_2026,
                    'en_mes':     dia.month == mes,
                })
            semanas.append(semana)
            lunes += timedelta(weeks=1)

        return semanas

    def get_dias_semana(self, lunes_str):
        """
        Retorna los 7 días de la semana dado el lunes
        en formato YYYY-MM-DD.
        """
        lunes = datetime.strptime(lunes_str, '%Y-%m-%d').date()
        dias  = []
        for i in range(7):
            dia = lunes + timedelta(days=i)
            dias.append({
                'fecha':      dia.strftime('%Y-%m-%d'),
                'dia_nombre': DIAS_ES[dia.weekday()],
                'dia_num':    dia.day,
                'mes':        MESES_ES[dia.month],
                'es_festivo': dia.strftime('%Y-%m-%d') in FESTIVOS_COLOMBIA_2026,
                'es_hoy':     dia == date.today(),
            })
        return dias

    # ── Gestión de horarios ───────────────────────────────────


    def crear_horario(self, area, sede, lunes_str, periodo='semana', turnos=None):
        """
        Crea un horario para un área y sede específica.
        periodo: 'semana' o 'mes'
        turnos: asignaciones del horario (opcional).
        Retorna el ID del horario creado.
        """
        nuevo_id = self._generar_id()
        horario = {
            'id': nuevo_id,
            'area': area,
            'sede': sede,
            'lunes': lunes_str,
            'periodo': periodo,
            'estado': 'borrador',
            'creado_en': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'turnos': turnos if turnos is not None else [],
        }

        self.horarios.append(horario)
        self._guardar()
        return nuevo_id


    def get_horario_por_id(self, horario_id):
        return next(
            (h for h in self.horarios if h['id'] == horario_id), None
        )

    def get_horarios_por_area(self, area, sede=None):
        result = [h for h in self.horarios if h['area'] == area]
        if sede:
            result = [h for h in result if h['sede'] == sede]
        return result

    def get_estado_areas(self):
        """
        Retorna el estado semáforo de cada área
        basado en hasta qué fecha tiene horario creado.
        verde  = al día (horario hasta fin de mes o más)
        amarillo = por vencer (menos de 7 días)
        rojo   = sin horario
        """
        hoy      = date.today()
        estados  = {}
        areas    = [
            'Cajeros', 'Prendas', 'Carnicería', 'Surtidores',
            'Cuarto Frío', 'Fruver', 'Bodega',
            'Supervisores', 'Administración'
        ]

        for area in areas:
            horarios_area = [
                h for h in self.horarios if h['area'] == area
            ]
            if not horarios_area:
                estados[area] = {
                    'estado':  'none',
                    'detalle': 'No se ha creado aún'
                }
                continue

            # Buscar el horario más reciente
            ultimo = max(
                horarios_area,
                key=lambda h: h['lunes']
            )
            lunes  = datetime.strptime(ultimo['lunes'], '%Y-%m-%d').date()

            if ultimo['periodo'] == 'mes':
                mes    = lunes.month
                anio   = lunes.year
                if mes == 12:
                    fin = date(anio + 1, 1, 1) - timedelta(days=1)
                else:
                    fin = date(anio, mes + 1, 1) - timedelta(days=1)
            else:
                fin = lunes + timedelta(days=6)

            dias_restantes = (fin - hoy).days

            if dias_restantes < 0:
                estados[area] = {
                    'estado':  'none',
                    'detalle': 'Horario vencido'
                }
            elif dias_restantes <= 7:
                estados[area] = {
                    'estado':  'warn',
                    'detalle': f"Creado hasta el {fin.day} de {MESES_ES[fin.month]}"
                }
            else:
                estados[area] = {
                    'estado':  'ok',
                    'detalle': f"Creado hasta el {fin.day} de {MESES_ES[fin.month]}"
                }

        return estados

    # ── Patrones por área ─────────────────────────────────────

    def get_horario_dia(self, area, dia_semana):
        """
        Retorna el horario correspondiente para un área
        según el día de la semana.
        dia_semana: 0=Lunes ... 6=Domingo
        """
        if area == 'Surtidores':
            if dia_semana in [0, 2, 4]:  # Lun, Mié, Vie
                return HORARIOS_AREA['Surtidores']['LMV']
            elif dia_semana in [1, 3, 5]:  # Mar, Jue, Sáb
                return HORARIOS_AREA['Surtidores']['MJS']
            else:  # Domingo
                return None  # Descanso

        if area == 'Fruver':
            if dia_semana in [0, 2, 4, 6]:  # Lun, Mié, Vie, Dom
                return HORARIOS_AREA['Fruver']['LMV_D']
            else:
                return HORARIOS_AREA['Fruver']['MJS']

        if area == 'Bodega':
            return HORARIOS_AREA['Bodega']['Normal']

        if area == 'Administración':
            if dia_semana <= 4:  # Lun a Vie
                return HORARIOS_AREA['Administración']['Normal']
            else:
                return None  # Fin de semana especial

        return HORARIOS_AREA.get(area, {})

    # ── Eventos especiales ────────────────────────────────────

    def crear_evento(self, nombre, fecha_inicio, fecha_fin,
                     areas_afectadas, descripcion=''):
        """
        Crea un evento especial que modifica el horario base.
        Ejemplos: Diciembre, Halloween, orden de Gerencia.
        """
        nuevo_id = len(self.eventos) + 1
        self.eventos.append({
            'id':             nuevo_id,
            'nombre':         nombre,
            'fecha_inicio':   fecha_inicio,
            'fecha_fin':      fecha_fin,
            'areas':          areas_afectadas,
            'descripcion':    descripcion,
            'creado_en':      datetime.now().strftime('%Y-%m-%d %H:%M'),
        })
        self._guardar()
        return nuevo_id

    def get_eventos_activos(self):
        """Retorna eventos vigentes en la fecha actual."""
        hoy = date.today().strftime('%Y-%m-%d')
        return [
            e for e in self.eventos
            if e['fecha_inicio'] <= hoy <= e['fecha_fin']
        ]

    def hay_evento_en_fecha(self, fecha_str):
        """Verifica si hay un evento especial en una fecha."""
        return any(
            e['fecha_inicio'] <= fecha_str <= e['fecha_fin']
            for e in self.eventos
        )

    # ── Helper ────────────────────────────────────────────────

    def _generar_id(self):
        if not self.horarios:
            return 1
        return max(h['id'] for h in self.horarios) + 1
    
    # ── Lógica específica Fruver ──────────────────────────────

    # Definición de jornadas
    JORNADAS_FRUVER = {
        'M': {
            'nombre': 'Mañana',
            'bloques': [('06:00', '14:00')],
            'horas': 8
        },
        'T': {
            'nombre': 'Tarde',
            'bloques': [('13:00', '21:00')],
            'horas': 8
        },
        'D': {
            'nombre': 'Partido',
            'bloques': [('06:00', '10:00'), ('17:00', '21:00')],
            'horas': 8
        },
        'R': {
            'nombre': 'Descanso',
            'bloques': [],
            'horas': 0
        }
    }

    # Combinaciones válidas por día entre dos empleados
    COMBINACIONES_VALIDAS = [
        ('M', 'T'), ('T', 'M'),
        ('M', 'D'), ('D', 'M'),
        ('M', 'R'), ('R', 'M'),
        ('T', 'R'), ('R', 'T'),
        ('D', 'R'), ('R', 'D'),
        ('M', 'M'),
    ]

    def generar_horario_fruver(self, empleados_centro,
                                empleados_principal,
                                lunes_str, semana_num=1):
        """
        Genera el horario semanal de Fruver para ambas sedes.

        empleados_centro: lista de 2 empleados de Hiper Centro
        empleados_principal: lista de 2 empleados de Hiper Principal
        lunes_str: fecha del lunes en formato YYYY-MM-DD
        semana_num: número de semana del mes (1-4) para rotación

        Retorna un dict con la asignación por fecha y empleado.
        """
        lunes = datetime.strptime(lunes_str, '%Y-%m-%d').date()
        dias  = [lunes + timedelta(days=i) for i in range(7)]

        horario = {}

        # Generar para cada sede
        for sede, empleados in [
            ('Centro',    empleados_centro),
            ('Principal', empleados_principal)
        ]:
            if len(empleados) < 2:
                continue

            emp1, emp2 = empleados[0], empleados[1]

        # Patrones reales extraídos del horario de Fruver
            patrones = {
                1: [  # Semana 1 — emp1 lleva mañanas
                    ('M', 'T'),     # Lunes
                    ('M', 'D'),     # Martes
                    ('R', 'M'),     # Miércoles — emp1 descansa
                    ('M', 'T'),     # Jueves
                    ('M', 'R'),     # Viernes — emp2 descansa
                    ('M', 'T'),     # Sábado
                    ('M', 'M'),     # Domingo
                ],
                2: [  # Semana 2 — emp2 lleva mañanas
                    ('R', 'M'),     # Lunes — emp1 descansa
                    ('D', 'M'),     # Martes
                    ('M', 'M'),     # Miércoles
                    ('T', 'M'),     # Jueves
                    ('M', 'M'),     # Viernes
                    ('T', 'M'),     # Sábado
                    ('M', 'M'),     # Domingo
                ],
                3: [  # Semana 3 — emp1 descansa más
                    ('M', 'R'),     # Lunes — emp2 descansa
                    ('M', 'D'),     # Martes
                    ('M', 'M'),     # Miércoles
                    (None, 'D'),    # Jueves — emp1 sin asignar
                    ('M', 'M'),     # Viernes
                    (None, 'D'),    # Sábado — emp1 sin asignar
                    ('R', 'M'),     # Domingo — emp1 descansa
                ],
                4: [  # Semana 4 — emp2 descansa más
                    ('M', 'T'),     # Lunes
                    ('D', None),    # Martes — emp2 sin asignar
                    ('M', 'M'),     # Miércoles
                    ('D', None),    # Jueves — emp2 sin asignar
                    ('M', 'R'),     # Viernes — emp2 descansa
                    ('D', None),    # Sábado — emp2 sin asignar
                    ('R', 'M'),     # Domingo — emp1 descansa
                ],
            }
            
    # Usar semana 1-4, cíclico
            idx    = ((semana_num - 1) % 4) + 1
            patron = patrones[idx]

            for i, dia in enumerate(dias):
                fecha_str = dia.strftime('%Y-%m-%d')
                j1, j2   = patron[i]

                if fecha_str not in horario:
                    horario[fecha_str] = {}

                # emp1
                horario[fecha_str][emp1['nombre']] = {
                    'sede':    sede,
                    'jornada': j1,
                    'detalle': self.JORNADAS_FRUVER[j1] if j1 else None,
                    'festivo': fecha_str in FESTIVOS_COLOMBIA_2026,
                }

                # emp2
                horario[fecha_str][emp2['nombre']] = {
                    'sede':    sede,
                    'jornada': j2,
                    'detalle': self.JORNADAS_FRUVER[j2] if j2 else None,
                    'festivo': fecha_str in FESTIVOS_COLOMBIA_2026,
                }
            else:
                    # Sin asignación — no es descanso
                    horario[fecha_str][emp1['nombre']] = {
                        'sede':    sede,
                        'jornada': None,
                        'detalle': None,
                        'festivo': fecha_str in FESTIVOS_COLOMBIA_2026,
                    }

        # emp2
            if j2 != 'None':
                    horario[fecha_str][emp2['nombre']] = {
                        'sede':    sede,
                        'jornada': j2,
                        'detalle': self.JORNADAS_FRUVER[j2],
                        'festivo': fecha_str in FESTIVOS_COLOMBIA_2026,
                    }
            else:
                    horario[fecha_str][emp2['nombre']] = {
                        'sede':    sede,
                        'jornada': None,
                        'detalle': None,
                        'festivo': fecha_str in FESTIVOS_COLOMBIA_2026,
                    }
        return horario
    
    def calcular_equidad_fruver(self, horario):
        """
        Calcula el balance de jornadas por empleado.
        Retorna un dict con conteos de M, T, D, R por empleado.
        """
        equidad = {}

        for fecha, asignaciones in horario.items():
                    for nombre, datos in asignaciones.items():
                        if nombre not in equidad:
                            equidad[nombre] = {
                                'M': 0, 'T': 0, 'D': 0, 'R': 0,
                                'horas_total': 0
                            }
                        j = datos['jornada']
                    
                    if j and j in equidad[nombre]:
                            equidad[nombre][j] += 1
                            equidad[nombre]['horas_total'] += (
                                self.JORNADAS_FRUVER[j]['horas']
                            )
        
        return equidad

    def validar_horario_fruver(self, horario):
        """
        Valida que el horario cumple las reglas básicas.
        Retorna lista de errores encontrados.
        """
        errores = []

        for fecha, asignaciones in horario.items():
            for nombre, datos in asignaciones.items():
                j = datos['jornada']
                # Validar que la jornada es válida
                if j is not None and j not in self.JORNADAS_FRUVER:
                    errores.append(
                        f'{fecha} — {nombre}: jornada {j} no válida'
                    )

        # Verificar equidad mínima — diferencia máxima de 2 días
        equidad = self.calcular_equidad_fruver(horario)
        nombres = list(equidad.keys())

        if len(nombres) >= 2:
            for tipo in ['M', 'T', 'D', 'R']:
                vals = [equidad[n][tipo] for n in nombres]
                if max(vals) - min(vals) > 2:
                    errores.append(
                        f'Desequilibrio en jornada {tipo}: '
                        f'{dict(zip(nombres, vals))}'
                    )

        return errores