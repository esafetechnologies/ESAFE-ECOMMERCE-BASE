# ESAFE Ecommerce Solution

ESAFE Ecommerce Solution is an open source ecommerce platform. **Developed and Maintained by Esafe Solutions.** Manage products, inventory, customers, orders, and payments from a connected business platform.

## Features

- Product catalogs with images, categories, variants, and specifications.
- Product search, filters, customer reviews, and wishlists.
- Shopping carts, quotations, coupons, and checkout.
- Stock availability and ERPNext order management.
- Payment gateway integration through the Payments app.
- Customer accounts, addresses, and order tracking.

## Installation

Use an existing Frappe Bench with compatible ERPNext and Payments apps installed. This branch declares Python 3.14 or later, Frappe 17 development or later, ERPNext 17 development or later, and Payments 0.0.1 or later in `pyproject.toml`.

From your Bench directory:

```sh
bench get-app https://github.com/esafetechnologies/ESAFE-ECOMMERCE-BASE.git
bench --site your-site.example install-app webshop
bench build --app webshop
bench --site your-site.example migrate
bench --site your-site.example clear-cache
```

For an existing installation checked out from this repository, update the checkout using your normal deployment process, then run the build, migrate, and clear-cache commands above. Restart production services as required by your hosting setup.

## Configuration

The modern storefront is available at `/store`, with sign-in at `/shop-login` and checkout at `/checkout`. See [Storefront deployment and Google sign-in setup](docs/STOREFRONT.md) for activation and verification.

1. Open **Webshop Settings** in Desk. The Website Item view also links to it as **ESAFE Ecommerce Settings**.
2. Enable the store and configure its company, price list, customer group, and cart options.
3. Configure payment gateway accounts before enabling checkout.
4. Create Website Items from your ERPNext items and configure images, prices, and stock warehouses.
5. Visit `/all-products` or `/shop-by-category` to browse the catalog.

The app name and storefront text brand are **ESAFE Ecommerce Solution**. The internal package and Bench app name remain `webshop`; existing DocType names, API paths, and database references are retained for compatibility. No custom logo, domain, or support email is assumed.

## Development

Repository: [ESAFE Ecommerce Solution](https://github.com/esafetechnologies/ESAFE-ECOMMERCE-BASE).

Run integration tests from a configured development Bench:

```sh
bench --site your-test-site.example run-tests --app webshop
```

Report issues and submit pull requests to this repository. Review changes on a development site before deploying to production.

## Attribution and license

ESAFE Ecommerce Solution is derived from [Frappe Webshop](https://github.com/frappe/webshop), originally developed by Frappe Technologies Pvt. Ltd. and contributors. Original copyright notices and authorship are preserved.

Distributed under the GNU General Public License v3. See [LICENSE](LICENSE).
