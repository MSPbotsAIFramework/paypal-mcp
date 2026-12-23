"""Per-tool wording and paging for the PayPal catalog tools."""
PAGING_PARAMS = (("page_size", "page"),)

EFFECTS = {
    "paypal_products_create": "Creates a new catalog product in the PayPal account; PayPal has no delete call for products, so it stays (its description, category and URLs can be changed later with paypal_products_patch). Send the same PayPal-Request-Id again to avoid a duplicate.",
    "paypal_products_patch": "Changes the description, category, image_url or home_url of an existing product. The old values are not kept; undo by patching the previous values back.",
}
