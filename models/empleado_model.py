"""
Modelo de empleados — Gestor de Horarios HK v1.0.0
Gestiona el registro de personal por área y sede sin límite de personas.
"""

import json
import os

# Ruta del archivo de datos

DATA_DIR  = os.path.join(os.path.dirname(__file__), '..', 'data')
DATA_FILE = os.path.join(DATA_DIR, 'empleados.json')

# ── Áreas válidas del supermercado ────────────────────────────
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

# ── Sedes válidas ─────────────────────────────────────────────
SEDES = [
    'Hiper Centro',
    'Hiper Principal',
]

# ── Jornadas válidas ──────────────────────────────────────────
JORNADAS = [
    'Mañana',
    'Tarde',
    'Partido',
]

 
 # __________________________________________-
 
class EmpleadoModel:
    def __init__(self):
        self.empleados = []
        self.parejas   = []
        self._asegurar_directorio()
        self._cargar()

    def _asegurar_directorio(self):
        """Crea la carpeta data si no existe."""
        os.makedirs(DATA_DIR, exist_ok=True)

    def _cargar(self):
        """Carga los datos desde el archivo JSON."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.empleados = data.get('empleados', [])
                self.parejas   = data.get('parejas', [])
            except Exception:
                self.empleados = []
                self.parejas   = []
        else:
            self.empleados = []
            self.parejas   = []
            self._guardar()

    def _guardar(self):
        """Guarda los datos en el archivo JSON."""
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump({
                'empleados': self.empleados,
                'parejas':   self.parejas,
            }, f, ensure_ascii=False, indent=2)

    # ── CRUD Empleados ────────────────────────────────────────
    
    def agregar_empleado(self, nombre, area, sede, jornada,
                         estado='activo' , orden =1):
        """
        Agrega un nuevo empleado.
        No hay límite de personas por área o sede.
        estado: 'activo', 'vacaciones', 'reemplazado'
        """
        for emp in self.empleados:
            if emp['nombre'].lower() == nombre.strip().lower():
                return None  # No agregar duplicado
            
        nuevo_id = self._generar_id()
        empleado = {
            'id':      nuevo_id,
            'nombre':  nombre.strip(),
            'area':    area,
            'sede':    sede,
            'jornada': jornada,
            'estado':  estado,
            'orden' : orden,
        }
        self.empleados.append(empleado)
        self._guardar()
        return nuevo_id

    def actualizar_empleado(self, emp_id, **kwargs):
        """Actualiza los datos de un empleado por su ID."""
        def actualizar_empleado(self, emp_id, **kwargs):
            for emp in self.empleados:
                if emp['id'] == emp_id:
                    for key, val in kwargs.items():
                        emp[key] = val  # permite agregar campos nuevos
                break
        self._guardar()

    def eliminar_empleado(self, emp_id):
        """Elimina un empleado y sus registros de pareja."""
        self.empleados = [
            e for e in self.empleados if e['id'] != emp_id
        ]
        self.parejas = [
            p for p in self.parejas
            if p['emp1_id'] != emp_id and p['emp2_id'] != emp_id
        ]
        self._guardar()

    def cambiar_estado(self, emp_id, estado):
        """
        Cambia el estado de un empleado.
        estados: 'activo', 'vacaciones', 'reemplazado'
        """
        self.actualizar_empleado(emp_id, estado=estado)

    # ── Consultas ─────────────────────────────────────────────

    def get_todos(self):
        """Retorna todos los empleados."""
        return self.empleados

    def get_por_area(self, area):
        """Retorna empleados de un área específica."""
        return [e for e in self.empleados if e['area'] == area]

    def get_por_sede(self, sede):
        """Retorna empleados de una sede específica."""
        return [e for e in self.empleados if e['sede'] == sede]

    def get_activos(self):
        """Retorna solo empleados activos."""
        return [e for e in self.empleados if e['estado'] == 'activo']

    def get_por_area_y_sede(self, area, sede):
        """Retorna empleados activos de un área y sede."""
        return [
            e for e in self.empleados
            if e['area'] == area
            and e['sede'] == sede
            and e['estado'] == 'activo'
        ]

    def get_por_id(self, emp_id):
        """Retorna un empleado por su ID."""
        return next(
            (e for e in self.empleados if e['id'] == emp_id), None
        )

    # ── Parejas ───────────────────────────────────────────────

    def registrar_pareja(self, emp1_id, emp2_id, nivel='urgente',
                         motivo='', fecha_creacion=None):
        from datetime import datetime
        if fecha_creacion is None:
            fecha_creacion = datetime.now().strftime('%d/%m/%Y %H:%M')
        for p in self.parejas:
            if (p['emp1_id'] == emp1_id and p['emp2_id'] == emp2_id) or \
               (p['emp1_id'] == emp2_id and p['emp2_id'] == emp1_id):
                return
        self.parejas.append({
            'emp1_id':        emp1_id,
            'emp2_id':        emp2_id,
            'activa':         True,
            'nivel':          nivel,
            'motivo':         motivo,
            'fecha_creacion': fecha_creacion,
        })
        self._guardar()

    def eliminar_pareja(self, emp1_id, emp2_id):
        """Elimina el registro de una pareja."""
        self.parejas = [
            p for p in self.parejas
            if not (
                (p['emp1_id'] == emp1_id and p['emp2_id'] == emp2_id) or
                (p['emp1_id'] == emp2_id and p['emp2_id'] == emp1_id)
            )
        ]
        self._guardar()

    def get_pareja(self, emp_id):
        """
        Retorna el ID del empleado con quien tiene pareja,
        o None si no tiene.
        """
        for p in self.parejas:
            if p['emp1_id'] == emp_id and p['activa']:
                return p['emp2_id']
            if p['emp2_id'] == emp_id and p['activa']:
                return p['emp1_id']
        return None

    def hay_conflicto_pareja(self, emp1_id, emp2_id, sede, jornada):
        """
        Verifica si dos empleados en pareja estarían
        en la misma sede Y misma jornada — conflicto.
        Retorna True si hay conflicto.
        """
        for p in self.parejas:
            es_pareja = (
                (p['emp1_id'] == emp1_id and p['emp2_id'] == emp2_id) or
                (p['emp1_id'] == emp2_id and p['emp2_id'] == emp1_id)
            )
            if es_pareja and p['activa']:
                emp1 = self.get_por_id(emp1_id)
                emp2 = self.get_por_id(emp2_id)
                if emp1 and emp2:
                    # Conflicto: misma sede Y misma jornada
                    if emp1['sede'] == emp2['sede'] == sede and \
                       emp1['jornada'] == emp2['jornada'] == jornada:
                        return True
        return False

    # ── Helper ────────────────────────────────────────────────

    def _generar_id(self):
        """Genera un ID único para el empleado."""
        if not self.empleados:
            return 1
        return max(e['id'] for e in self.empleados) + 1