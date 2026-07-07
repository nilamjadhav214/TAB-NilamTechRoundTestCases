from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

class ProductReturnRequest(models.Model):
    _name = 'product.return.request'
    _description = 'Product Return Request'
    _inherit = ['mail.thread']

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    
    partner_id = fields.Many2one('res.partner', string='Customer', required=True, tracking=True)
    
    sale_order_id = fields.Many2one(
        'sale.order', 
        string='Sale Order', 
        required=True,
        domain="[('partner_id', '=', partner_id), ('state', 'in', ['sale', 'done'])]",
        tracking=True
    )
    
    product_id = fields.Many2one(
        'product.product', 
        string='Product', 
        required=True,
        domain="[('id', 'in', allowed_product_ids)]",
        tracking=True
    )

    allowed_product_ids = fields.Many2many(
        'product.product',
        compute='_compute_allowed_product_ids'
    )
    
    quantity = fields.Float(string='Quantity', required=True, default=1.0, tracking=True)
    
    reason = fields.Selection([
        ('damaged', 'Damaged'),
        ('wrong_item', 'Wrong Item'),
        ('no_longer_needed', 'No Longer Needed'),
        ('other', 'Other')
    ], string='Reason', required=True, tracking=True)
    
    reason_note = fields.Text(string='Reason Note')
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='draft', tracking=True, required=True)

    @api.depends('sale_order_id', 'sale_order_id.order_line')
    def _compute_allowed_product_ids(self):
        for request in self:
            if request.sale_order_id:
                request.allowed_product_ids = request.sale_order_id.order_line.mapped('product_id')
            else:
                request.allowed_product_ids = self.env['product.product']

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('product.return.request') or _('New')
        return super().create(vals_list)

    @api.constrains('reason', 'reason_note')
    def _check_reason_note(self):
        for request in self:
            if request.reason == 'other' and not request.reason_note:
                raise ValidationError(_("Reason note is required when reason is 'Other'."))

    @api.constrains('quantity', 'product_id', 'sale_order_id', 'state')
    def _check_quantity(self):
        for request in self:
            if request.quantity <= 0:
                raise ValidationError(_("Return quantity must be strictly positive."))
            if request.sale_order_id and request.product_id:
                lines = request.sale_order_id.order_line.filtered(lambda l: l.product_id == request.product_id)
                delivered_qty = sum(lines.mapped('qty_delivered'))
                
                # Fetch all active (non-rejected) return requests for this SO and product
                all_requests = self.env['product.return.request'].search([
                    ('sale_order_id', '=', request.sale_order_id.id),
                    ('product_id', '=', request.product_id.id),
                    ('state', '!=', 'rejected')
                ])
                total_returned = sum(all_requests.mapped('quantity'))
                
                if request.state != 'rejected' and total_returned > delivered_qty:
                    prev_qty = total_returned - request.quantity
                    raise ValidationError(_(
                        "Total returned quantity (%(tot_qty)s) cannot exceed the delivered quantity (%(del_qty)s) of product %(prod)s on order %(order)s. "
                        "(Currently requesting %(qty)s, previously requested %(prev_qty)s)",
                        tot_qty=total_returned,
                        del_qty=delivered_qty,
                        prod=request.product_id.display_name,
                        order=request.sale_order_id.name,
                        qty=request.quantity,
                        prev_qty=prev_qty
                    ))

    def action_submit(self):
        for request in self:
            if request.state == 'draft':
                request.state = 'submitted'
                
    def action_approve(self):
        for request in self:
            if request.state == 'submitted':
                request.state = 'approved'
                msg = _("Return %s approved for %s x %s", request.name, request.quantity, request.product_id.display_name)
                request.sale_order_id.message_post(body=msg)

    def action_reject(self):
        for request in self:
            if request.state == 'submitted':
                request.state = 'rejected'

    @api.ondelete(at_uninstall=False)
    def _unlink_except_draft(self):
        for request in self:
            if request.state != 'draft':
                raise UserError(_("You can only delete return requests in draft state."))
