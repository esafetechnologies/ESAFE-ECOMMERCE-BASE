# Storefront verification

The reference is [esafe-store-concept.png](esafe-store-concept.png). The implementation was rendered from the actual Jinja templates using a temporary Frappe base-layout substitute and explicit sample catalog/address data. This verifies templates and custom CSS/JavaScript, not the deployed Frappe theme or backend. No sample products, prices, addresses, OAuth URLs, or mock APIs are included in production routes.

Chrome was controlled through the built-in browser tools after the in-app browser could not connect to loopback. A temporary local Python server avoided a host reverse-DNS timeout. Desktop was checked at the concept's 1536 × 1024 dimensions, and mobile at 390 × 844; temporary viewport settings were reset. The concept and latest browser screenshot were also inspected with `view_image`.

| Comparison | Result / adjustment |
| --- | --- |
| Copy | Hero heading, supporting copy, primary actions, and collection heading retained. An ESAFE wordmark dot and a View all products link are deliberate additions. |
| Palette | True white background, navy text, blue buttons, and cool blue studio image retained; no image tint or overlay. |
| Layout | Split hero, open four-column collection, and navy checkout band retained. Hero spacing and media aspect ratio adjusted after screenshot comparison to keep the backpack handle visible. |
| Typography | Serif display headings and sans-serif controls retained. Mobile heading sizing was reduced to keep the headline on two readable lines. Input text corrected to 16px and controls checked at 48px high. |
| Imagery | Standalone generated hero saved in the app's public assets. Product cards intentionally use live catalog imagery, titles, prices, and actions instead of the concept's decorative products. The sample preview repeats the hero as a fixture image. |
| Responsive behavior | Mobile navigation wraps, hero stacks, and product rail becomes two columns. Storefront and checkout have no horizontal overflow at 390px. |
| Checkout interactions | Terms validation displays an inline error; separate billing toggles its fieldset; editing details disables Place order until saved. |
| Login fallback | Configured-Google layout inspected; missing-provider state hides Google and retains email login. Live Google authentication was not attempted. |

Saved evidence: [desktop](esafe-store-desktop.jpg), [mobile](esafe-store-mobile.jpg), [checkout](esafe-checkout-desktop.jpg).

The main visual direction was compared faithfully against the concept, with the functional catalog and navigation differences recorded above. Pixel-perfect fidelity and end-to-end OAuth/payment behavior cannot be certified until checked on a configured live Frappe development site. The temporary base-layout substitute does not establish integration with an installed site's theme.

Automated checks: 14 Python checkout unit tests, 2 JavaScript guest-cart handoff tests, syntax parsing of all 95 Python files, JavaScript syntax checks, TOML parsing, Jinja rendering of storefront/login/checkout/empty states, and `git diff --check`.
