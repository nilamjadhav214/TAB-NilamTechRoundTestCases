{
    'name': 'Product Return Request',
    'version': '18.0.1.0.0',
    'category': 'Sales',
    'summary': 'Manage customer product return requests.',
    'description': """
        This module allows internal users to create product return requests for sale orders.
        Return Managers can approve or reject these requests.
    """,
    'author': 'Nilam Jadhav',
    'depends': ['sale_management', 'mail', 'stock'],
    'data': [
        'security/product_return_groups.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'views/product_return_request_views.xml',
        'views/sale_order_views.xml',
        'views/menu_views.xml',
    ],
    
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
