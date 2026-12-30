

// Required documents
const documents = {
    "Mobile Number Update": [
        "Bank Passbook",
        "Identity Proof",
        "Mobile Number Update Form",
        "Passport Size Photograph (if required by bank)"
    ]
};


// Display selected service documents and form
function showDocuments() {

    const service = document.getElementById("service").value;
    const result = document.getElementById("documents");
    const form = document.getElementById("sampleForm");

    if (!service || !services[service]) {
        result.innerHTML = "";
        form.innerHTML = "";
        return;
    }

    result.innerHTML = `
        <h3>Required Documents</h3>
        ${services[service].map(doc => `
            <p>
                <label>
                    <input type="checkbox">
                    ${doc}
                </label>
            </p>
        `).join("")}
    `;

    form.innerHTML = sampleForms[service] || "";
}


// Submit sample form to Flask backend
async function submitSample(event) {

    if (event) {
        event.preventDefault();
    }

 const service = document.getElementById("service").value;

    const sampleForm = document.getElementById("sampleApplication");

    if (!service || !sampleForm) {
        alert("Please select a banking service.");
        return;
    }

    const customerInput = sampleForm.querySelector(
        '[name="customer_name"], #customer_name'
    );

    if (!customerInput || !customerInput.value.trim()) {
        alert("Please enter customer name in the sample form.");
        return;
    }

    // Collect sample form fields
    const formData = new FormData();

    sampleForm.querySelectorAll("input, select, textarea").forEach(field => {

        if (!field.name || field.type === "checkbox" ||
            field.type === "radio" || field.type === "file") {
            return;
        }

        formData.append(field.name, field.value);
    });

    const details = Object.fromEntries(formData.entries());

    try {

        const response = await fetch("/submit", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                customer_name: customerInput.value.trim(),

                service_type: service,

                details: JSON.stringify(details)

            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Submission failed");
        }

        alert("Sample request submitted successfully!");

        // Clear sample form fields
        sampleForm.querySelectorAll("input, textarea, select")
            .forEach(field => {
                if (field.type !== "checkbox" && field.type !== "radio") {
                    field.value = "";
                } else {
                    field.checked = false;
                }
            });

    } catch (error) {

        console.error("Submission error:", error);

        alert("Unable to submit. Please check Flask server.");

    }
}
document.getElementById("registerForm").addEventListener("submit", function(e) {
    e.preventDefault();

    document.getElementById("registrationPage").style.display = "none";
    document.getElementById("servicesPage").style.display = "block";
});

// Stop the sample form from reloading the page
document.getElementById("sampleApplication").addEventListener("submit", submitSample);
