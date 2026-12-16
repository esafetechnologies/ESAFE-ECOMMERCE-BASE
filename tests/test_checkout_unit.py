"""Run without Bench: python -m unittest discover -s tests -v.

These tests exercise checkout's authorization and address boundaries with mocked
Frappe persistence. A real Bench is still required for pricing/payment integration.
"""

import importlib.util
import json
import sys
import unittest
from contextlib import nullcontext
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock, patch


class CheckoutValidationError(Exception):
	pass


class CheckoutTests(unittest.TestCase):
	def setUp(self):
		self.frappe = ModuleType("frappe")
		self.frappe._ = lambda value: value
		self.frappe.whitelist = lambda **kwargs: lambda fn: fn
		self.frappe.session = SimpleNamespace(user="shopper@example.test")
		self.frappe.PermissionError = PermissionError
		self.frappe.parse_json = lambda value: json.loads(value) if isinstance(value, str) else value
		def throw(message, exc=CheckoutValidationError):
			raise exc(message)
		self.frappe.throw = throw
		self.settings = SimpleNamespace(enabled=1, enable_checkout=1)
		self.frappe.get_cached_doc = MagicMock(return_value=self.settings)
		self.frappe.db = MagicMock()
		self.frappe.db.exists.return_value = True
		self.address = MagicMock()
		self.address.name = "My address"
		self.frappe.new_doc = MagicMock(return_value=self.address)
		self.frappe.get_doc = MagicMock(return_value=self.address)
		utils = ModuleType("frappe.utils")
		utils.cint = lambda value: int(value or 0)
		utils.cstr = lambda value: str(value) if value is not None else ""
		cart = ModuleType("webshop.webshop.shopping_cart.cart")
		for name in ("_get_cart_quotation", "apply_cart_settings", "get_address_docs", "get_party", "get_shipping_rules", "place_order"):
			setattr(cart, name, MagicMock())
		cart.system_permissions = nullcontext
		cart.get_address_docs.return_value = [SimpleNamespace(name="My address")]
		cart.get_shipping_rules.return_value = ["Local Delivery"]
		self.party = SimpleNamespace(doctype="Customer", name="CUSTOMER-1")
		cart.get_party.return_value = self.party
		self.quote = SimpleNamespace(items=[1], shipping_address_name="My address", customer_address="My address", terms="Terms", flags=SimpleNamespace(), save=MagicMock())
		cart._get_cart_quotation.return_value = self.quote
		self.cart = cart
		address_module = ModuleType("frappe.contacts.doctype.address.address")
		address_module.get_address_display = lambda value: "Rendered address"
		self.modules = patch.dict(sys.modules, {"frappe": self.frappe, "frappe.utils": utils, "webshop.webshop.shopping_cart.cart": cart, "frappe.contacts.doctype.address.address": address_module})
		self.modules.start()
		self.addCleanup(self.modules.stop)
		spec = importlib.util.spec_from_file_location("checkout_under_test", Path(__file__).resolve().parents[1] / "webshop/webshop/checkout.py")
		self.checkout = importlib.util.module_from_spec(spec)
		spec.loader.exec_module(self.checkout)
		self.values = dict(address_title="My home", address_line1="1 Test Street", city="Colombo", country="Sri Lanka", phone="0110000000")
		self.address.get.side_effect = self.values.get

	def test_guest_cannot_checkout(self):
		self.frappe.session.user = "Guest"
		with self.assertRaises(PermissionError):
			self.checkout.require_checkout()

	def test_disabled_checkout_is_rejected(self):
		self.settings.enable_checkout = 0
		with self.assertRaises(CheckoutValidationError):
			self.checkout.require_checkout()

	def test_foreign_address_is_rejected_before_loading(self):
		with self.assertRaises(PermissionError):
			self.checkout.save_address(self.values, "Shipping", self.party, "Other customer address")
		self.frappe.get_doc.assert_not_called()

	def test_new_address_is_linked_to_current_party_and_fields_are_allowlisted(self):
		self.checkout.save_address({**self.values, "owner": "Administrator", "name": "victim", "links": [{"link_name": "Other customer"}]}, "Shipping", self.party)
		self.address.append.assert_called_once_with("links", {"link_doctype": "Customer", "link_name": "CUSTOMER-1"})
		written = self.address.update.call_args.args[0]
		self.assertNotIn("owner", written)
		self.assertNotIn("links", written)
		self.assertNotIn("name", written)

	def test_missing_required_field_is_rejected(self):
		with self.assertRaises(CheckoutValidationError):
			self.checkout.save_address({**self.values, "city": " "}, "Shipping", self.party)
		self.address.save.assert_not_called()

	def test_unknown_country_is_rejected(self):
		self.frappe.db.exists.return_value = False
		with self.assertRaises(CheckoutValidationError):
			self.checkout.save_address(self.values, "Shipping", self.party)

	def test_same_billing_saves_one_address_and_reprices_quote(self):
		self.checkout.save_address = MagicMock(return_value="My address")
		self.checkout.save_details(self.values, same_billing="1")
		self.checkout.save_address.assert_called_once()
		self.assertEqual(self.quote.customer_address, self.quote.shipping_address_name)
		self.cart.apply_cart_settings.assert_called_once_with(self.party, self.quote)
		self.quote.save.assert_called_once()

	def test_separate_billing_does_not_overwrite_shared_shipping_address(self):
		self.checkout.save_address = MagicMock(side_effect=["My address", "Billing address"])
		self.checkout.save_details(self.values, billing=self.values, same_billing="0")
		self.assertEqual(self.checkout.save_address.call_args_list[1].args[-1], None)
		self.assertEqual(self.quote.customer_address, "Billing address")

	def test_inapplicable_shipping_method_is_rejected(self):
		self.checkout.save_address = MagicMock(return_value="My address")
		with self.assertRaises(CheckoutValidationError):
			self.checkout.save_details(self.values, shipping_rule="Foreign shipping")
		self.quote.save.assert_not_called()

	def test_empty_cart_cannot_save(self):
		self.quote.items = []
		with self.assertRaises(CheckoutValidationError):
			self.checkout.save_details(self.values)

	def test_order_requires_terms_acceptance(self):
		with self.assertRaises(CheckoutValidationError):
			self.checkout.submit_order(accept_terms="0")
		self.cart.place_order.assert_not_called()

	def test_order_rejects_foreign_address(self):
		self.quote.customer_address = "Someone else's address"
		with self.assertRaises(PermissionError):
			self.checkout.submit_order(accept_terms="1")
		self.cart.place_order.assert_not_called()

	def test_valid_order_delegates_to_existing_order_flow(self):
		self.cart.place_order.return_value = "ORDER-1"
		self.assertEqual(self.checkout.submit_order(accept_terms="1"), "ORDER-1")

	def test_order_requires_complete_saved_address(self):
		self.values["phone"] = ""
		with self.assertRaises(CheckoutValidationError):
			self.checkout.submit_order(accept_terms="1")
		self.cart.place_order.assert_not_called()


if __name__ == "__main__":
	unittest.main()
