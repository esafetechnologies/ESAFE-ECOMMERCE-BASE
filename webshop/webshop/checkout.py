"""Customer-scoped checkout operations. Pricing and orders stay in ERPNext."""

import frappe
from frappe import _
from frappe.utils import cint, cstr

from webshop.webshop.shopping_cart.cart import (
	_get_cart_quotation,
	apply_cart_settings,
	get_address_docs,
	get_party,
	get_shipping_rules,
	place_order,
	system_permissions,
)

ADDRESS_FIELDS = (
	"address_title", "address_line1", "address_line2", "city", "state", "country", "pincode", "phone"
)


def require_checkout():
	if frappe.session.user == "Guest":
		frappe.throw(_("Please sign in to continue."), frappe.PermissionError)
	settings = frappe.get_cached_doc("Webshop Settings")
	if not settings.enabled or not settings.enable_checkout:
		frappe.throw(_("Online checkout is not available. Please contact the store."))
	return settings


def save_address(values, address_type, party, existing_name=None):
	values = frappe.parse_json(values) or {}
	if not isinstance(values, dict):
		frappe.throw(_("Please provide valid address details."))
	clean = {field: cstr(values.get(field, "")).strip() for field in ADDRESS_FIELDS}
	for field in ("address_title", "address_line1", "city", "country", "phone"):
		if not clean[field]:
			frappe.throw(_("Please complete all required address fields."))
	if not frappe.db.exists("Country", clean["country"]):
		frappe.throw(_("Please select a valid country."))
	owned = {address.name for address in get_address_docs(party=party)}
	if existing_name and existing_name not in owned:
		frappe.throw(_("This address does not belong to your account."), frappe.PermissionError)
	address = frappe.get_doc("Address", existing_name) if existing_name else frappe.new_doc("Address")
	address.update(clean)
	address.address_type = address_type
	if not existing_name:
		address.append("links", {"link_doctype": party.doctype, "link_name": party.name})
	address.save(ignore_permissions=True)
	return address.name


@frappe.whitelist(methods=["POST"])
def save_details(shipping, billing=None, same_billing=1, shipping_rule=None):
	require_checkout()
	party = get_party()
	quotation = _get_cart_quotation(party)
	if not quotation.items:
		frappe.throw(_("Your cart is empty."))
	shipping_name = save_address(shipping, "Shipping", party, quotation.shipping_address_name)
	if cint(same_billing):
		billing_name = shipping_name
	else:
		existing_billing = quotation.customer_address
		if existing_billing == shipping_name:
			existing_billing = None
		billing_name = save_address(billing, "Billing", party, existing_billing)
	quotation.shipping_address_name = shipping_name
	quotation.customer_address = billing_name
	from frappe.contacts.doctype.address.address import get_address_display

	quotation.shipping_address = get_address_display(frappe.get_doc("Address", shipping_name).as_dict())
	quotation.address_display = get_address_display(frappe.get_doc("Address", billing_name).as_dict())
	valid_rules = get_shipping_rules(quotation)
	if shipping_rule and shipping_rule not in valid_rules:
		frappe.throw(_("Choose a shipping method available for your delivery country."))
	quotation.shipping_rule = shipping_rule or (valid_rules[0] if valid_rules else None)
	apply_cart_settings(party, quotation)
	quotation.flags.ignore_permissions = True
	with system_permissions():
		quotation.save()
	return {"saved": True}


@frappe.whitelist(methods=["POST"])
def submit_order(accept_terms=0):
	require_checkout()
	quotation = _get_cart_quotation()
	owned = {address.name for address in get_address_docs()}
	if not quotation.shipping_address_name or not quotation.customer_address:
		frappe.throw(_("Save your delivery and billing details before placing your order."))
	if quotation.shipping_address_name not in owned or quotation.customer_address not in owned:
		frappe.throw(_("Please select addresses that belong to your account."), frappe.PermissionError)
	for name in {quotation.shipping_address_name, quotation.customer_address}:
		address = frappe.get_doc("Address", name)
		if not all(address.get(field) for field in ("address_title", "address_line1", "city", "country", "phone")):
			frappe.throw(_("Please complete and save your address details."))
	if quotation.terms and not cint(accept_terms):
		frappe.throw(_("Please accept the terms and conditions."))
	return place_order()
