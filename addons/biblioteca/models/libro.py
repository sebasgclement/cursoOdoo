from odoo import api, models, fields


class Libro(models.Model):
    _name = 'biblioteca.libro'
    _description = 'Libro de la biblioteca'

    name = fields.Char(string='Titulo', required=True)
    autor = fields.Char(string='Autor')
    anio_publicacion = fields.Integer(string='Anio de publicacion')
    paginas = fields.Integer(string='Cantidad de paginas')
    disponible = fields.Boolean(string='Disponible', compute='_compute_disponible', store=True)
    resumen = fields.Text(string='Resumen')
    # NIVEL 3: solo los administradores ven este campo
    precio_costo = fields.Float(string='Precio de costo', groups='base.group_system')
    prestamo_ids = fields.One2many('biblioteca.prestamo', 'libro_id', string='Prestamos')

    @api.depends('prestamo_ids.estado')
    def _compute_disponible(self):
        for libro in self:
            libro.disponible = not any(p.estado == 'prestado' for p in libro.prestamo_ids)
    
