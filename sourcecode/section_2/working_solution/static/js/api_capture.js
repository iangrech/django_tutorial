/*
 * Section 2, Challenge 2: a client-side wizard whose final sentence is built
 * by two genuine API calls.  No frameworks and no CDN are needed.
 */
(() => {
    "use strict";

    const root = document.querySelector("[data-api-capture]");
    if (!root) {
        return;
    }

    const form = root.querySelector("#api-capture-form");
    const steps = Array.from(root.querySelectorAll("[data-step]"));
    const progressDots = Array.from(root.querySelectorAll("[data-progress-dot]"));
    const progress = root.querySelector(".wizard-progress");
    const stepNumber = root.querySelector("[data-step-number]");
    const resultPanel = root.querySelector("[data-api-result]");
    const sentenceOutput = root.querySelector("[data-sentence]");
    const formError = root.querySelector("[data-form-error]");
    const submitButton = root.querySelector("[data-submit]");
    const restartButton = root.querySelector("[data-restart]");
    const csrfToken = form.querySelector("[name=csrfmiddlewaretoken]").value;

    const ageUrl = root.dataset.ageUrl;
    const buildUrl = root.dataset.buildUrl;

    let currentStep = 0;

    function field(name) {
        return form.elements.namedItem(name);
    }

    function errorFor(name) {
        return root.querySelector(`[data-error-for="${name}"]`);
    }

    function clearFieldError(name) {
        const error = errorFor(name);
        if (error) {
            error.textContent = "";
            error.hidden = true;
        }
        const input = field(name);
        if (input && input.closest(".field")) {
            input.closest(".field").classList.remove("has-error");
        }
    }

    function setFieldError(name, message) {
        const error = errorFor(name);
        if (error) {
            error.textContent = message;
            error.hidden = false;
        }
        const input = field(name);
        if (input && input.closest(".field")) {
            input.closest(".field").classList.add("has-error");
        }
    }

    function clearErrors() {
        form.querySelectorAll("[data-error-for]").forEach((element) => {
            element.textContent = "";
            element.hidden = true;
        });
        form.querySelectorAll(".field.has-error").forEach((element) => {
            element.classList.remove("has-error");
        });
        formError.textContent = "";
        formError.hidden = true;
    }

    function showFormError(message) {
        formError.textContent = message;
        formError.hidden = false;
    }

    function showStep(index, { focus = true } = {}) {
        currentStep = index;
        steps.forEach((step, stepIndex) => {
            step.hidden = stepIndex !== index;
        });
        progressDots.forEach((dot, dotIndex) => {
            dot.classList.toggle("is-done", dotIndex < index);
            dot.classList.toggle("is-current", dotIndex === index);
        });
        stepNumber.textContent = String(index + 1);
        if (focus) {
            const control = steps[index].querySelector("input, select");
            if (control) {
                control.focus();
            }
        }
    }

    function todayAsIsoDate() {
        const now = new Date();
        const month = String(now.getMonth() + 1).padStart(2, "0");
        const day = String(now.getDate()).padStart(2, "0");
        return `${now.getFullYear()}-${month}-${day}`;
    }

    function validateStep(index) {
        clearErrors();
        const name = ["first_name", "surname", "country", "date_of_birth"][index];
        const control = field(name);
        const value = control.value.trim();
        let message = "";

        if (!value) {
            message = {
                first_name: "Enter your first name.",
                surname: "Enter your surname.",
                country: "Choose a country.",
                date_of_birth: "Choose your date of birth.",
            }[name];
        } else if (name === "date_of_birth") {
            if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
                message = "Enter a valid date in YYYY-MM-DD format.";
            } else if (value > todayAsIsoDate()) {
                message = "Date of birth cannot be in the future.";
            }
        }

        if (message) {
            setFieldError(name, message);
            control.focus();
            return false;
        }
        return true;
    }

    function payloadMessages(payload) {
        if (!payload) {
            return "";
        }
        if (Array.isArray(payload)) {
            return payload.map(payloadMessages).filter(Boolean).join(" ");
        }
        if (typeof payload === "object") {
            return Object.values(payload)
                .map(payloadMessages)
                .filter(Boolean)
                .join(" ");
        }
        return String(payload);
    }

    async function postJson(url, payload) {
        const response = await fetch(url, {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "X-CSRFToken": csrfToken,
            },
            body: JSON.stringify(payload),
        });

        let data = null;
        try {
            data = await response.json();
        } catch (parseError) {
            data = null;
        }

        if (!response.ok) {
            const error = new Error(`API request failed with ${response.status}.`);
            error.payload = data;
            throw error;
        }
        return data;
    }

    async function finishCapture() {
        if (!validateStep(3)) {
            return;
        }

        const firstName = field("first_name").value.trim();
        const surname = field("surname").value.trim();
        const country = field("country").value;
        const birthDate = field("date_of_birth").value;

        const originalLabel = submitButton.textContent;
        submitButton.disabled = true;
        submitButton.textContent = "Calling the API\u2026";

        try {
            // Call 1: let Django calculate the exact completed age.
            const ageResponse = await postJson(ageUrl, {
                birth_date: birthDate,
            });

            // Call 2: let the API join all the sentence parts, including the
            // age text returned by the first call.
            const sentenceResponse = await postJson(buildUrl, {
                parts: [
                    firstName,
                    surname,
                    "from",
                    country,
                    "is",
                    ageResponse.age,
                    "old.",
                ],
            });

            sentenceOutput.textContent = sentenceResponse.result;
            form.hidden = true;
            progress.hidden = true;
            stepNumber.parentElement.hidden = true;
            resultPanel.hidden = false;
            resultPanel.focus();
        } catch (error) {
            const birthErrors = error.payload
                ? payloadMessages(error.payload.birth_date)
                : "";
            if (birthErrors) {
                showStep(3);
                setFieldError("date_of_birth", birthErrors);
                showFormError("The API rejected that date of birth. Please check it.");
            } else {
                const details = payloadMessages(error.payload);
                showFormError(
                    details
                        ? `The API could not use those details: ${details}`
                        : "The API request failed. Check your connection and try again."
                );
            }
        } finally {
            submitButton.disabled = false;
            submitButton.textContent = originalLabel;
        }
    }

    form.addEventListener("click", (event) => {
        const nextButton = event.target.closest("[data-next]");
        if (nextButton) {
            if (validateStep(currentStep)) {
                showStep(currentStep + 1);
            }
            return;
        }

        const backButton = event.target.closest("[data-back]");
        if (backButton) {
            clearErrors();
            showStep(Math.max(0, currentStep - 1));
        }
    });

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        finishCapture();
    });

    form.querySelectorAll("input, select").forEach((control) => {
        control.addEventListener("input", () => {
            clearFieldError(control.name);
        });
        control.addEventListener("change", () => {
            clearFieldError(control.name);
        });
    });

    restartButton.addEventListener("click", () => {
        form.reset();
        clearErrors();
        form.hidden = false;
        progress.hidden = false;
        stepNumber.parentElement.hidden = false;
        resultPanel.hidden = true;
        progressDots.forEach((dot) => dot.classList.remove("is-done"));
        showStep(0);
    });

    showStep(0, { focus: false });
})();
