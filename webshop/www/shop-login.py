from urllib.parse import urlencode

import frappe
from frappe.www.login import get_context as get_login_context
from frappe.utils.oauth import get_oauth2_authorize_url

no_cache = 1


def get_context(context):
	# Reuse Frappe's provider discovery, credential checks, state and redirect validation.
	redirect_to = frappe.form_dict.get("redirect-to") or "/store"
	# Store login only returns to known storefront routes, never an external URL.
	if redirect_to not in ("/store", "/store?resume-cart=1", "/checkout", "/all-products"):
		redirect_to = "/store"
	if frappe.session.user != "Guest":
		frappe.local.flags.redirect_location = redirect_to
		raise frappe.Redirect
	get_login_context(context)
	context.title = "Sign in | ESAFE"
	context.body_class = "esafe-store"
	context.is_guest = True
	context.google_login = next(
		(provider for provider in context.provider_logins if provider["provider_name"] == "Google"), None
	)
	if context.google_login:
		context.google_login["auth_url"] = get_oauth2_authorize_url(context.google_login["name"], redirect_to)
	context.email_login_url = "/login?" + urlencode({"redirect-to": redirect_to})
