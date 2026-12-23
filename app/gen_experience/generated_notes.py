"""Per-tool wording for the PayPal web experience profile tools."""
EFFECTS = {
    "paypal_web_profile_create": "Creates a new profile in the PayPal account. Undo by deleting it (paypal_web_profile_delete); no payments are affected.",
    "paypal_web_profile_update": "Overwrites the whole profile: every setting not in the body is removed and the old values are not kept. Undo only by sending the old profile again, so read it first.",
    "paypal_web_profile_partial_update": "Changes only the patched settings of the profile; the old values are not kept. Undo by patching them back.",
    "paypal_web_profile_delete": "Permanently deletes the profile; it cannot be restored (create a new one instead). Checkouts that still name this profile ID will no longer find it.",
}
