import frappe

from webshop.webshop.product_data_engine.query import ProductQuery

no_cache = 1
sitemap = 1


def get_context(context):
	context.title = "ESAFE Ecommerce Solution"
	context.body_class = "esafe-store"
	context.no_header = True
	context.is_guest = frappe.session.user == "Guest"
	settings = frappe.get_cached_doc("Webshop Settings")
	context.store_settings = settings
	context.products = []
	if not settings.login_required_to_view_products or not context.is_guest:
		engine = ProductQuery()
		engine.page_length = 4
		context.products = engine.query(attributes={}, fields={})["items"]
