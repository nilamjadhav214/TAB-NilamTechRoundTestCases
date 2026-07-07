from odoo import fields, models

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    return_request_count = fields.Integer(compute='_compute_return_request_count', string='Return Requests')

    def _compute_return_request_count(self):
        for order in self:
            order.return_request_count = self.env['product.return.request'].search_count([
                ('sale_order_id', '=', order.id)
            ])

    def action_view_return_requests(self):
        self.ensure_one()
        return {
            'name': 'Return Requests',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'product.return.request',
            'domain': [('sale_order_id', '=', self.id)],
            'context': {'default_sale_order_id': self.id, 'default_partner_id': self.partner_id.id},
        }
