from odoo import api, fields, models

class Socio(models.Model):
    _name = 'biblioteca.socio'
    _description = "Socio de la biblioteca"

    name = fields.Char(string='Nombre', required=True)
    email = fields.Char(string='Email')
    active = fields.Boolean(string='Activo', default=True)
    prestamo_ids = fields.One2many('biblioteca.prestamo', 'socio_id', string='Prestamos')

    prestamos_activos = fields.Integer(string='Préstamos activos', compute='_compute_prestamos_activos')

    @api.depends('prestamo_ids.estado')
    def _compute_prestamos_activos(self):
        for socio in self:
            socio.prestamos_activos = len(socio.prestamo_ids.filtered(lambda p: p.estado == 'prestado'))