frappe.ready(() => {
	const form = document.getElementById("esafe-checkout-form");
	if (!form) return;
	const sameBilling = document.getElementById("esafe-same-billing");
	const billing = document.getElementById("esafe-billing");
	const placeOrder = document.getElementById("esafe-place-order");
	const originalCountry = form.elements["shipping-country"].value;
	let saving = false;
	let ordering = false;
	const dirty = () => { placeOrder.disabled = true; };
	form.addEventListener("input", dirty);
	form.addEventListener("change", dirty);
	sameBilling.addEventListener("change", () => {
		billing.hidden = sameBilling.checked;
		billing.disabled = sameBilling.checked;
	});
	const readAddress = (prefix) => Object.fromEntries(
		Array.from(form.elements).filter((field) => field.name.startsWith(`${prefix}-`))
			.map((field) => [field.name.slice(prefix.length + 1), field.value.trim()])
	);
	form.addEventListener("submit", async (event) => {
		event.preventDefault();
		if (saving) return;
		saving = true;
		const button = form.querySelector('[type="submit"]');
		const error = document.getElementById("esafe-address-error");
		error.textContent = "";
		button.disabled = true;
		try {
			const result = await frappe.call({
				method: "webshop.webshop.checkout.save_details", type: "POST",
				args: {
					shipping: readAddress("shipping"), billing: readAddress("billing"),
					same_billing: sameBilling.checked ? 1 : 0,
					shipping_rule: form.elements["shipping-country"].value === originalCountry
						? form.elements.shipping_rule?.value || "" : "",
				},
			});
			if (!result.exc) location.reload();
			else error.textContent = __("Please check your address and try again.");
		} catch (_) { error.textContent = __("Your details could not be saved. Check your connection and try again."); }
		finally { saving = false; button.disabled = false; }
	});
	placeOrder.addEventListener("click", async () => {
		if (ordering || placeOrder.disabled) return;
		const terms = document.getElementById("esafe-accept-terms");
		const error = document.getElementById("esafe-order-error");
		error.textContent = "";
		if (terms && !terms.checked) { error.textContent = __("Please accept the terms and conditions."); terms.focus(); return; }
		ordering = true;
		placeOrder.disabled = true;
		placeOrder.textContent = __("Placing your order…");
		try {
			const result = await frappe.call({ method: "webshop.webshop.checkout.submit_order", type: "POST", args: { accept_terms: terms?.checked ? 1 : 0 } });
			if (!result.exc && result.message) location.assign(`/orders/${encodeURIComponent(result.message)}`);
			else error.textContent = __("Your order could not be placed. Please review your details.");
		} catch (_) { error.textContent = __("We could not confirm your order. Check My orders before trying again."); }
		finally { ordering = false; placeOrder.disabled = false; placeOrder.textContent = __("Place order"); }
	});
});
