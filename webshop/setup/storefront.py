import frappe


def configure_storefront():
	"""Apply the ESAFE credit and initialize the landing page only once."""
	settings = frappe.get_single("Website Settings")
	credit = "Developed and Maintained by Esafe Solutions"
	first_setup = not frappe.db.get_default("esafe_storefront_configured")
	changed = settings.footer_powered != credit
	settings.footer_powered = credit
	if first_setup:
		settings.home_page = "store"
		settings.app_name = "ESAFE Ecommerce Solution"
		settings.brand_html = "ESAFE Ecommerce Solution"
	if first_setup or changed:
		settings.save(ignore_permissions=True)
	if first_setup:
		frappe.db.set_default("esafe_storefront_configured", "1")
