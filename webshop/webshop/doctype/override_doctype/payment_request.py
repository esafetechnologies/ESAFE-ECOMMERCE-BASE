import frappe
from erpnext.accounts.doctype.payment_request.payment_request import (
	PaymentRequest as OriginalPaymentRequest,
	get_gateway_details,
)
from frappe.utils import get_url


class PaymentRequest(OriginalPaymentRequest):
	def on_payment_authorized(self, status=None):
		if not status:
			return

		if status not in ("Authorized", "Completed"):
			return

		if not hasattr(frappe.local, "session"):
			return

		if frappe.local.session.user == "Guest":
			return

		cart_settings = frappe.get_doc("Webshop Settings")

		if not cart_settings.enabled:
			return

		success_url = cart_settings.payment_success_url
		redirect_to = get_url("/orders/{0}".format(self.reference_name))

		if success_url:
			redirect_to = (
				{
					"Orders": "/orders",
					"Invoices": "/invoices",
					"My Account": "/me",
				}
			).get(success_url, "/me")

		self.set_as_paid()

		return redirect_to

	@staticmethod
	def get_gateway_details(args):
		args = frappe._dict(args)
		if args.order_type == "Shopping Cart":
			cart_settings = frappe.get_cached_doc("Webshop Settings")
			args.payment_gateway_account = cart_settings.payment_gateway_account
		return get_gateway_details(args)
