# ESAFE storefront

The storefront is implemented inside the existing Frappe app. It uses real Website Items, the existing shopping cart, and ERPNext order/payment processing. No separate frontend service or authentication database is needed.

## Routes

- `/store`: responsive landing page with the first four ranked, published catalog items. Catalog login restrictions, price visibility, variants, and stock settings are respected. An unpublished/empty catalog shows an empty state rather than invented products.
- `/shop-login`: Google-first sign-in when the configured Google provider is available, with the standard Frappe login as an email fallback. Frappe owns OAuth credentials, state, callback validation, signup policy, and sessions.
- `/checkout`: customer delivery/billing details and ERPNext-priced order review. Customers save details to refresh shipping and totals, place an order, then pay from the existing order page.
- `/cart`: item quantities, notes, coupons, and a link to the new checkout.

When guests add a product, the selected item is retained in session storage for the current browser tab. After sign-in, it is added through the real cart API before checkout opens. If storage is blocked, sign-in still works, but the guest must add the product again.

## Deploy

From the Bench that contains this checkout:

```sh
bench build --app webshop
bench --site YOUR-SITE migrate
bench --site YOUR-SITE clear-cache
```

Restart production services using the hosting provider's normal deployment process. On the first installation/migration with this feature, ESAFE sets Website Settings → Home Page to `store`, and updates the site's text branding. Subsequent migrations preserve an administrator's homepage choice. The app's default homepage hook also points to `store`.

The internal app name remains `webshop` for existing installations and API compatibility. The `ESAFE Ecommerce Settings` button still opens the existing `Webshop Settings` DocType.

Public branding uses **Developed and Maintained by Esafe Solutions**. This credit appears on the store, sign-in, and checkout pages, and replaces the standard framework footer through the website context. Migration also updates Website Settings → Footer Powered By on existing installations, while preserving the administrator's homepage choice after initial setup. Technical framework references and original source attribution remain in developer documentation and copyright notices.

## Activate Google sign-in

Google sign-in cannot be activated from source code alone: the deployed site needs its own Google OAuth client credentials.

1. In Google Cloud, configure your OAuth consent screen and create an OAuth client of type **Web application** for your store.
2. Register your site's exact HTTPS origin and this redirect URI, replacing the domain with your deployed store:

   ```text
   https://YOUR-STORE-DOMAIN/api/method/frappe.integrations.oauth2_logins.login_via_google
   ```

3. In Frappe Desk, create/open **Social Login Key**, choose **Google**, enter the client ID and client secret, and enable social login. Use the endpoints populated by Frappe's Google provider preset.
4. Review Website Settings → Disable signups. If new customers should self-register through Google, allow signups according to your store's policy. Existing-user-only stores can retain their restriction.
5. Clear the website cache. In a private browser, open `/shop-login?redirect-to=%2Fcheckout`, sign in with a permitted test account, and verify the return to checkout.

Secrets belong in Frappe's password fields or your deployment's protected configuration, never in Git, client JavaScript, screenshots, or documentation.

References: [Frappe Social Login Key](https://docs.frappe.io/framework/user/en/guides/integration/social_login_key), [Frappe social login setup](https://docs.frappe.io/framework/user/en/guides/deployment/how-to-enable-social-logins).

## Activate checkout

Configure and enable the store in **Webshop Settings**: company, selling price list, customer group, stock warehouses, quotation series, checkout, and payment gateway account. Configure payment credentials in the Payments app and applicable shipping rules/countries, taxes, and terms in ERPNext. The app does not invent prices, payment credentials, free shipping, or delivery promises.

The checkout accepts only address fields and links newly created addresses to the signed-in customer's party. Existing addresses must belong to that party. ERPNext calculates pricing, taxes, stock availability, and orders. Payment remains on the supported ERPNext order/payment flow; no card details pass through the custom form.

## Verification

Run the focused tests without Bench:

```sh
python -m unittest discover -s tests -v
node --test tests/cart_login_handoff.test.cjs
```

Run the existing integration suite in a configured development Bench:

```sh
bench --site YOUR-TEST-SITE run-tests --app webshop
```

Before production, test Google sign-in/new-user policy, guest cart restoration, separate billing, changing delivery countries, coupons, out-of-stock rejection, payment success/cancellation, and duplicate-click handling with a gateway sandbox. The local template preview uses sample data and does not establish live OAuth, ERPNext pricing, or gateway correctness.

## Visual assets

The design concept is `docs/esafe-store-concept.png`. The shipped hero is `webshop/public/images/esafe-hero.png`, created with the built-in Image Gen tool. Its prompt specified an unbranded studio still life of black headphones, a navy backpack, and white sneakers on pale blue blocks, with no text. This is decorative campaign imagery; actual product cards use the store's own Website Item images and content.
