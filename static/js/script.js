
const scanForm = document.getElementById("scanForm");
const emailInput = document.getElementById("emailInput");
const scanButton = document.getElementById("scanButton");
const buttonText = document.getElementById("buttonText");

const loading = document.getElementById("loading");
const result = document.getElementById("result");

const charCount = document.getElementById("charCount");

// Character counter
emailInput.addEventListener("input", () => {
    charCount.textContent =
        `${emailInput.value.length} / 50000`;
});


// Email scanning
scanForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const email = emailInput.value.trim();

    if (!email) {
        alert("Please enter an email message.");
        return;
    }

    scanButton.disabled = true;
    buttonText.textContent = "Analyzing...";

    result.classList.add("hidden");
    loading.classList.remove("hidden");

    try {

        const formData = new FormData();
        formData.append("email", email);

        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Scanning failed.");
        }

        displayResult(data);

        await loadDashboard();
        await loadHistory();

    } catch (error) {

        alert(error.message);

    } finally {

        loading.classList.add("hidden");
        scanButton.disabled = false;
        buttonText.textContent = "✦ Analyze Email";

    }

});


// Display prediction result
function displayResult(data) {

    result.classList.remove(
        "hidden",
        "spam",
        "legitimate"
    );

    const isSpam = data.prediction === "Spam";

    result.classList.add(
        isSpam ? "spam" : "legitimate"
    );

    document.getElementById("resultIcon").textContent =
        isSpam ? "⚠" : "✓";

    document.getElementById("prediction").textContent =
        data.prediction;

    document.getElementById("resultMessage").textContent =
        data.message;

    document.getElementById("confidence").textContent =
        `${data.confidence}%`;

}


// Load dashboard statistics
async function loadDashboard() {

    try {

        const response = await fetch("/stats");
        const data = await response.json();

        document.getElementById("totalScanned").textContent =
            data.total_scanned;

        document.getElementById("spamDetected").textContent =
            data.spam_detected;

        document.getElementById("legitimateEmails").textContent =
            data.legitimate_emails;

    } catch (error) {

        console.error("Dashboard error:", error);

    }

}


// Load scan history
async function loadHistory() {

    try {

        const response = await fetch("/history");
        const records = await response.json();

        const historyBody =
            document.getElementById("historyBody");

        if (records.length === 0) {

            historyBody.innerHTML = `
                <tr>
                    <td colspan="4" class="empty-state">
                        No scan history available yet.
                    </td>
                </tr>
            `;

            return;
        }

        historyBody.innerHTML = records.map(record => {

            const predictionClass =
                record.prediction === "Spam"
                ? "badge-spam"
                : "badge-legitimate";

            const safeEmail = escapeHTML(record.email_text);

            return `
                <tr>
                    <td class="email-cell" title="${safeEmail}">
                        ${safeEmail}
                    </td>

                    <td>
                        <span class="${predictionClass}">
                            ${escapeHTML(record.prediction)}
                        </span>
                    </td>

                    <td>${Number(record.confidence).toFixed(2)}%</td>

                    <td>${escapeHTML(record.scanned_at)}</td>
                </tr>
            `;

        }).join("");

    } catch (error) {

        console.error("History error:", error);

    }

}


// Escape text before displaying it in HTML
function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);

}


// Load data when page opens
document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();
    loadHistory();

});
