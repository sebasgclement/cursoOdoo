from odoo import api, fields, models
from odoo.exceptions import UserError

class DevolverWizard(models.TransientModel):
    _name = 'biblioteca.devolver.wizard'
    _description = 'Devolver varios préstamos'

    prestamo_ids = fields.Many2many('biblioteca.prestamo', string='Préstamos')
    nota = fields.Char(string='Nota para el historial')

    @api.model
    def default_get(self, campos):
        valores = super().default_get(campos)
        ids = self.env.context.get('active_ids', [])
        valores['prestamo_ids'] = [(6, 0, ids)]
        return valores

    def action_confirmar(self):
        prestados = self.prestamo_ids.filtered(lambda p: p.estado == 'prestado')
        if not prestados:
            raise UserError('Ninguno de los préstamos elegidos está prestado.')
        prestados.action_devolver()
        if self.nota:
            for prestamo in prestados:
                prestamo.message_post(body=self.nota)
        return {'type' : 'ir.actions.act_window_close'}