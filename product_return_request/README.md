# Product Return Request Module

# Overview
This module allows internal users to create product return requests against existing sale orders. It includes specific validation to ensure return quantities do not exceed the delivered quantities on the order.

# Features
- Create return requests for specific sale order lines.
- auto-generated reference via ir.sequence (e.g., RET/00001)
- Validation for requested quantity against delivered quantity.
- Manager approval workflow via a dedicated "Return Manager" security group.
- Smart button on Sale Orders to view related return requests.
- Odoo 18 compliant views using '<list>' and updated attribute syntax ('invisible="state != 'draft'"').
- Chatter logging on the related sale order upon return request approval.

# Installation
1. Place the 'product_return_request' folder in your Odoo 'addons' directory (e.g. 'addons/custom').
2. Update the app list in Odoo with Developer Mode enabled.
3. Install the "Product Return Request" module.

# Assumptions Made
- A return request is directly tied to a specific sale order and product.
- Only products present on the selected sale order can be selected (achieved via computed 'allowed_product_id'` and domain).
- The 'qty_delivered' field on the 'sale.order.line' is used as the source of truth for maximum return quantity.
- Regular internal users ('base.group_user') can create and submit requests; approval requires the "Return Manager" group.
- regular internal users: see only their own requests
- A monthly grouping filter on creation date has been added as the default search filter for the list view.
