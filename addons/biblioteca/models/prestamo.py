from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

MAXIMO_PRESTAMOS_POR_SOCIO = 3


class Prestamo(models.Model):
    _name = 'biblioteca.prestamo'
    _description = 'Préstamo de libro'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_prestamo desc, id desc'

    libro_id = fields.Many2one('biblioteca.libro', string='Libro', required=True, ondelete='restrict')
    socio_id = fields.Many2one('biblioteca.socio', string='Socio', required=True, ondelete='restrict')
    fecha_prestamo = fields.Date(string='Fecha de préstamo', required=True, default=fields.Date.context_today)
    fecha_vencimiento = fields.Date(
        string='Vence el',
        required=True,
        tracking=True,
        default=lambda self: fields.Date.context_today(self) + timedelta(days=14),
    )
    fecha_devolucion = fields.Date(string='Devuelto el', readonly=True)
    estado = fields.Selection(
        [('borrador', 'Borrador'), ('prestado', 'Prestado'), ('devuelto', 'Devuelto')],
        string='Estado',
        required=True,
        default='borrador',
        tracking=True,
    )
    dias_atraso = fields.Integer(string='Días de atraso', compute='_compute_dias_atraso')

    # ---------- Campos calculados ----------

    @api.depends('libro_id', 'socio_id')
    def _compute_display_name(self):
        for prestamo in self:
            prestamo.display_name = f'{prestamo.libro_id.name or "?"} → {prestamo.socio_id.name or "?"}'

    @api.depends('estado', 'fecha_vencimiento', 'fecha_devolucion')
    def _compute_dias_atraso(self):
        hoy = fields.Date.context_today(self)
        for prestamo in self:
            if prestamo.estado == 'borrador' or not prestamo.fecha_vencimiento:
                prestamo.dias_atraso = 0
                continue
            fin = prestamo.fecha_devolucion or hoy
            prestamo.dias_atraso = max((fin - prestamo.fecha_vencimiento).days, 0)

    # ---------- Validaciones ----------

    @api.constrains('fecha_prestamo', 'fecha_vencimiento')
    def _check_fechas(self):
        for prestamo in self:
            if prestamo.fecha_vencimiento < prestamo.fecha_prestamo:
                raise ValidationError('La fecha de vencimiento no puede ser anterior a la del préstamo.')

    @api.constrains('libro_id', 'estado')
    def _check_libro_no_prestado(self):
        for prestamo in self.filtered(lambda p: p.estado == 'prestado'):
            otros = self.search_count([
                ('libro_id', '=', prestamo.libro_id.id),
                ('estado', '=', 'prestado'),
                ('id', '!=', prestamo.id),
            ])
            if otros:
                raise ValidationError(f'"{prestamo.libro_id.name}" ya está prestado.')

    @api.constrains('socio_id', 'estado')
    def _check_maximo_por_socio(self):
        for prestamo in self.filtered(lambda p: p.estado == 'prestado'):
            activos = self.search_count([
                ('socio_id', '=', prestamo.socio_id.id),
                ('estado', '=', 'prestado'),
            ])
            if activos > MAXIMO_PRESTAMOS_POR_SOCIO:
                raise ValidationError(
                    f'{prestamo.socio_id.name} ya tiene {MAXIMO_PRESTAMOS_POR_SOCIO} libros prestados.'
                )

    # ---------- Botones ----------

    def action_prestar(self):
        for prestamo in self:
            if prestamo.estado != 'borrador':
                raise UserError('Solo se puede prestar un préstamo en borrador.')
        self.write({'estado': 'prestado'})

    def action_devolver(self):
        for prestamo in self:
            if prestamo.estado != 'prestado':
                raise UserError('Solo se puede devolver un libro que está prestado.')
        self.write({
            'estado': 'devuelto',
            'fecha_devolucion': fields.Date.context_today(self),
        })
