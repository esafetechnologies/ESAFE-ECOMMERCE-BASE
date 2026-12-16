frappe.ready(() => {
	document.querySelectorAll(".esafe-add-to-cart").forEach((button) => {
		button.addEventListener("click", () => {
			webshop.webshop.shopping_cart.update_cart({
				item_code: button.dataset.itemCode,
				qty: 1,
				btn: button,
				callback: (result) => {
					if (!result.exc) {
						document.getElementById("esafe-cart-status").textContent = __("Added to your cart.");
						button.textContent = __("In your cart");
						button.disabled = true;
					}
				},
			});
		});
	});
	if (frappe.session.user !== "Guest" && new URLSearchParams(location.search).has("resume-cart")) {
		let pending;
		try { pending = JSON.parse(sessionStorage.getItem("esafe_pending_cart")); } catch (_) { /* Storage may be unavailable. */ }
		if (!pending || !pending.item_code) return;
		webshop.webshop.shopping_cart.update_cart({
			...pending,
			callback: (result) => {
				if (!result.exc) {
					try { sessionStorage.removeItem("esafe_pending_cart"); } catch (_) { /* Storage may be unavailable. */ }
					location.assign("/checkout");
				}
			},
		});
	}
});
