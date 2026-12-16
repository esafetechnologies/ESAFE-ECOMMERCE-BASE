const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

function setup(storageBlocked = false) {
	const values = new Map();
	const shoppingCart = {};
	const context = {
		frappe: {provide() {}, ready() {}, session: {user: 'Guest'}},
		webshop: {webshop: {shopping_cart: shoppingCart}},
		window: {location: {}},
		$: {extend: Object.assign},
		sessionStorage: {setItem(key, value) {if (storageBlocked) throw Error('Blocked'); values.set(key, value);}},
	};
	vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../webshop/public/js/shopping_cart.js'), 'utf8'), context);
	return {context, values, shoppingCart};
}

test('Guest cart action keeps the selected product and returns via the Google-first login page', () => {
	const {context, values, shoppingCart} = setup();
	shoppingCart.update_cart({item_code: 'ITEM-1', qty: 2, additional_notes: 'Blue'});
	assert.deepEqual(JSON.parse(values.get('esafe_pending_cart')), {item_code: 'ITEM-1', qty: 2, additional_notes: 'Blue'});
	assert.equal(context.window.location.href, '/shop-login?redirect-to=%2Fstore%3Fresume-cart%3D1');
});

test('Blocked browser storage still permits sign-in', () => {
	const {context, shoppingCart} = setup(true);
	assert.doesNotThrow(() => shoppingCart.update_cart({item_code: 'ITEM-1', qty: 1}));
	assert.equal(context.window.location.href, '/shop-login?redirect-to=%2Fcheckout');
});
