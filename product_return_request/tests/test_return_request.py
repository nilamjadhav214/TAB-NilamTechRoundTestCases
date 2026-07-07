from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError

class TestReturnRequest(TransactionCase):
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env['res.partner'].create({'name': 'Test Partner'})
        cls.product = cls.env['product.product'].create({
            'name': 'Test Product',
            'type': 'consu',
        })
        
        cls.sale_order = cls.env['sale.order'].create({
            'partner_id': cls.partner.id,
            'order_line': [
                (0, 0, {
                    'product_id': cls.product.id,
                    'product_uom_qty': 5,
                    'price_unit': 100.0,
                })
            ]
        })
        cls.sale_order.action_confirm()
        
        cls.sale_order.order_line[0].qty_delivered = 3

    def test_return_quantity_validation_success(self):
        """Test that return request is allowed if quantity <= delivered quantity"""
        return_req = self.env['product.return.request'].create({
            'partner_id': self.partner.id,
            'sale_order_id': self.sale_order.id,
            'product_id': self.product.id,
            'quantity': 2,
            'reason': 'damaged',
        })
        self.assertEqual(return_req.quantity, 2)

    def test_return_quantity_validation_exceed(self):
        """Test that return request raises ValidationError if quantity > delivered quantity"""
        with self.assertRaises(ValidationError):
            self.env['product.return.request'].create({
                'partner_id': self.partner.id,
                'sale_order_id': self.sale_order.id,
                'product_id': self.product.id,
                'quantity': 4,
                'reason': 'damaged',
            })
