# ── Controlador del panel principal ──────────────────────────
"""
Controlador del panel principal — Gestor de Horarios HK v1.0.0
Conecta PanelView con los modelos de horarios y empleados.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.horario_model import HorarioModel
from models.empleado_model import EmpleadoModel


class PanelController:
    def __init__(self, view):
        self.view            = view
        self.view.controller = self
        self.horario_model   = HorarioModel()
        self.empleado_model  = EmpleadoModel()

        # Cargar estado real del semáforo al iniciar
        self.actualizar_semaforo()

    # ── Navegación ────────────────────────────────────────────

    def cambiar_seccion(self, key):
        """Cambia la sección activa en el sidebar."""
        self.view._set_nav_activo(key)
        
        if key == 'personal':
            self.abrir_personal()
            
        elif key == 'parejas':
            self.abrir_restricciones()

        elif key == 'horarios':
            self.abrir_horario_fruver()
            
    # ── Modo oscuro/claro ─────────────────────────────────────

    def toggle_modo(self):
        """Alterna entre modo oscuro y claro."""
        self.view.modo_oscuro = not self.view.modo_oscuro
        self.view.actualizar_modo()

    # ── Semáforo de áreas ─────────────────────────────────────

    def actualizar_semaforo(self):
        """
        Consulta el modelo y actualiza el estado
        de cada tarjeta de área en el panel.
        """
        estados = self.horario_model.get_estado_areas()

        areas_orden = [
            'Cajeros', 'Prendas', 'Carnicería',
            'Surtidores', 'Cuarto Frío', 'Fruver',
            'Bodega', 'Supervisores', 'Administración',
        ]

        colores = {
            'ok':   {'fg': self.view.C['ok'],      'bg': self.view.C['ok_bg']},
            'warn': {'fg': self.view.C['warn'],     'bg': self.view.C['warn_bg']},
            'none': {'fg': self.view.C['none_col'], 'bg': self.view.C['none_bg']},
        }
        textos = {
            'ok':   '✓ Al día',
            'warn': '⚠ Por vencer',
            'none': '✗ Sin horario',
        }

        for i, area in enumerate(areas_orden):
            if area in estados and i < len(self.view.area_badge):
                est     = estados[area]['estado']
                detalle = estados[area]['detalle']
                col     = colores[est]
                texto   = textos[est]

                # Actualizar badge
                self.view.area_badge[i].configure(
                    text=texto,
                    fg=col['fg'],
                    bg=col['bg']
                )
                # Actualizar detalle
                self.view.area_detalle[i].configure(
                    text=detalle
                )

    # ── Crear horario ─────────────────────────────────────────

    def abrir_crear_horario(self):
        """
        Abre el diálogo para crear un nuevo horario.
        Detecta automáticamente la semana actual.
        """
        from views.crear_horario_view import CrearHorarioView
        CrearHorarioView(
            self.view.root,
            self.horario_model,
            self.empleado_model,
            callback=self.actualizar_semaforo
        )
    
    def abrir_personal(self):
        from views.personal_view import PersonalView
        PersonalView(
            self.view.root,
            self.empleado_model,
            self.view.C,
            callback=self.actualizar_semaforo
        )
        
    def abrir_restricciones(self):
        from views.restricciones_view import RestriccionesView
        RestriccionesView(
            self.view.root,
            self.empleado_model,
            self.view.C
        )
        
    def abrir_horario_fruver(self):
        from views.horario_fruver_view import HorarioFruverView
        HorarioFruverView(
            self.view.root,
            self.horario_model,
            self.empleado_model,
            self.view.C,
            callback=self.actualizar_semaforo
        )
    
    