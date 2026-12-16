import frappe

from webshop.webshop.shopping_cart.cart import get_address_docs, get_cart_quotation

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/shop-login?redirect-to=%2Fcheckout"
		raise frappe.Redirect
	context.title = "Checkout | ESAFE"
	context.body_class = "esafe-store"
	context.no_header = True
	context.is_guest = False
	context.update(get_cart_quotation())
	context.countries = frappe.get_all("Country", pluck="name", order_by="name asc")
	addresses = {address.name: address for address in get_address_docs()}
	context.shipping = addresses.get(context.doc.shipping_address_name, frappe._dict())
	context.billing = addresses.get(context.doc.customer_address, frappe._dict())
	context.same_billing = not context.doc.customer_address or context.doc.customer_address == context.doc.shipping_address_name
	context.checkout_ready = all(
		address and all(address.get(field) for field in ("address_title", "address_line1", "city", "country", "phone"))
		for address in (context.shipping, context.billing)
	)
