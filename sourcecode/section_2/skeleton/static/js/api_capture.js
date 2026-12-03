/*
 * Section 2, Challenge 2 TODO: API-powered capture wizard.
 *
 * Suggested implementation:
 * 1. Keep the current step in a variable and show/hide the .wizard-step blocks.
 * 2. Validate each visible field and render messages in [data-error-for].
 * 3. On the final step, fetch():
 *      POST /api/age/            {"birth_date": "..."}
 *      POST /api/build-string/   {"parts": [first, surname, "from", country,
 *                                            "is", age, "old."]}
 *    Send the CSRF token in an X-CSRFToken header.
 * 4. Put the build-string API's result into [data-sentence].
 * 5. Display API field errors rather than using alert().
 */
(() => {
    "use strict";

    const root = document.querySelector("[data-api-capture]");
    if (!root) {
        return;
    }

    // TODO: implement the wizard here.
    console.info("api-capture scaffold: implement the TODO in this file.");
})();
