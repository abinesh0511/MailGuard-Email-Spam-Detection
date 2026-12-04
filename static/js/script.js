
// ==========================================
// MAILGUARD - MAIN JAVASCRIPT
// ==========================================

const $ = (id) => document.getElementById(id);


// ==========================================
// CHARACTER COUNTER
// ==========================================

function initializeCharacterCounter() {

    const emailInput = $("emailInput");
    const charCount = $("charCount");

    if (!emailInput || !charCount) return;

    const updateCounter = () => {
        charCount.textContent =
            `${emailInput.value.length} / 50000`;
    };

    emailInput.addEventListener("input", updateCounter);

    updateCounter();
}


// ==========================================
// EMAIL SCANNING
// ==========================================

function initializeScanner() {

    const scanForm = $("scanForm");
    const scanButton = $("scanButton");
    const buttonText = $("buttonText");
    const emailInput = $("emailInput");

    const loading = $("loading");
    const scanLoading = $("scanLoading");
    const result = $("result");

    if (!scanForm || !emailInput || !scanButton) {
        console.error("MAILGUARD scanner elements not found.");
        return;
    }

    scanForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const email = emailInput.value.trim();

        if (!email) {
            alert("Please enter an email message.");
            return;
        }

        if (email.length > 50000) {
            alert("Email is too long. Maximum 50,000 characters.");
            return;
        }

        // Start loading
        scanButton.disabled = true;

        if (buttonText) {
            buttonText.textContent = "Analyzing...";
        }

        if (loading) {
            loading.classList.remove("hidden");
        }

        if (scanLoading) {
            scanLoading.classList.remove("hidden");
        }

        if (result) {
            result.classList.add("hidden");
        }

        try {

            const formData = new FormData();

            formData.append("email", email);

            const response = await fetch("/predict", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(
                    data.message || "Email scanning failed."
                );
            }

            // Display prediction
            displayResult(data);
            if (result) {
    setTimeout(() => {
        result.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }, 150);
}

            // Refresh dashboard and history
            await Promise.all([
                loadDashboard(),
                loadHistory()
            ]);

        } catch (error) {

            console.error("Scanning error:", error);

            alert(error.message || "Something went wrong.");

        } finally {

            // Stop loading
            if (loading) {
                loading.classList.add("hidden");
            }

            if (scanLoading) {
                scanLoading.classList.add("hidden");
            }

            scanButton.disabled = false;

            if (buttonText) {
                buttonText.textContent = "✦ Analyze Email";
            }

        }

    });

}


// ==========================================
// DISPLAY PREDICTION RESULT
// ==========================================

function displayResult(data) {

    const result = $("result");

    if (!result) {
        console.error("Result container not found.");
        return;
    }

    result.classList.remove(
        "hidden",
        "spam",
        "legitimate"
    );

    const isSpam = data.prediction === "Spam";

    result.classList.add(
        isSpam ? "spam" : "legitimate"
    );


    // PREDICTION DETAILS

    const resultIcon = $("resultIcon");
    const prediction = $("prediction");
    const resultMessage = $("resultMessage");

    if (resultIcon) {
        resultIcon.textContent = isSpam ? "⚠" : "✓";
    }

    if (prediction) {
        prediction.textContent = data.prediction;
    }

    if (resultMessage) {
        resultMessage.textContent = data.message;
    }


    // CONFIDENCE PERCENTAGE

    const confidenceScore = Math.min(
        100,
        Math.max(0, Number(data.confidence) || 0)
    );

    const confidence = $("confidence");
    const confidenceValue = $("confidenceValue");

    if (confidence) {
        confidence.textContent =
            `${confidenceScore.toFixed(2)}%`;
    }

    if (confidenceValue) {
        confidenceValue.textContent =
            `${confidenceScore.toFixed(2)}%`;
    }


    // CONFIDENCE CIRCLE

    const confidenceRing = $("confidenceRing");

    if (confidenceRing) {

        confidenceRing.style.setProperty(
            "--score",
            `${confidenceScore}%`
        );

    }


    // SPAM PROBABILITY

    const spamScore = Math.min(
        100,
        Math.max(0, Number(data.spam_probability) || 0)
    );

    const spamProbability = $("spamProbability");
    const spamBar = $("spamBar");

    if (spamProbability) {
        spamProbability.textContent =
            `${spamScore.toFixed(2)}%`;
    }

    if (spamBar) {
        spamBar.style.width = `${spamScore}%`;
        spamBar.setAttribute("aria-valuenow", spamScore);
    }


    // LEGITIMATE PROBABILITY

    const legitimateScore = Math.min(
        100,
        Math.max(0, Number(data.legitimate_probability) || 0)
    );

    const legitimateProbability = $("legitimateProbability");
    const legitimateBar = $("legitimateBar");

    if (legitimateProbability) {
        legitimateProbability.textContent =
            `${legitimateScore.toFixed(2)}%`;
    }

    if (legitimateBar) {
        legitimateBar.style.width = `${legitimateScore}%`;
        legitimateBar.setAttribute(
            "aria-valuenow",
            legitimateScore
        );
    }

}


// ==========================================
// LOAD DASHBOARD STATISTICS
// ==========================================

async function loadDashboard() {

    try {

        const response = await fetch("/stats");

        if (!response.ok) {
            throw new Error("Unable to load dashboard.");
        }

        const data = await response.json();

        const totalScanned = $("totalScanned");
        const spamDetected = $("spamDetected");
        const legitimateEmails = $("legitimateEmails");

        if (totalScanned) {
            totalScanned.textContent = data.total_scanned;
        }

        if (spamDetected) {
            spamDetected.textContent = data.spam_detected;
        }

        if (legitimateEmails) {
            legitimateEmails.textContent =
                data.legitimate_emails;
        }

        // Update chart labels if available
        if ($("chartTotal")) {
            $("chartTotal").textContent = data.total_scanned;
        }

        if ($("chartSpam")) {
            $("chartSpam").textContent = data.spam_detected;
        }

        if ($("chartLegitimate")) {
            $("chartLegitimate").textContent =
                data.legitimate_emails;
        }

    } catch (error) {

        console.error("Dashboard error:", error);

    }

}


// ==========================================
// LOAD SCAN HISTORY
// ==========================================

async function loadHistory() {

    try {

        const response = await fetch("/history");

        if (!response.ok) {
            throw new Error("Unable to load scan history.");
        }

        const records = await response.json();

        const historyBody = $("historyBody");

        if (!historyBody) return;

        const historyCount = $("historyCount");

        if (historyCount) {
            historyCount.textContent = records.length;
        }

        if (!records.length) {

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

            return `
                <tr>
                    <td class="email-cell"
                        title="${escapeHTML(record.email_text)}">
                        ${escapeHTML(record.email_text)}
                    </td>

                    <td>
                        <span class="${predictionClass}">
                            ${escapeHTML(record.prediction)}
                        </span>
                    </td>

                    <td>
                        ${Number(record.confidence).toFixed(2)}%
                    </td>

                    <td>
                        ${escapeHTML(record.scanned_at)}
                    </td>
                </tr>
            `;

        }).join("");

    } catch (error) {

        console.error("History error:", error);

    }

}


// ==========================================
// HTML ESCAPE FUNCTION
// ==========================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => ({

        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"

    })[character]);

}


// ==========================================
// INITIALIZE APPLICATION
// ==========================================

function initializeMailGuard() {

    initializeCharacterCounter();

    initializeScanner();

    loadDashboard();

    loadHistory();

    console.log("MAILGUARD initialized successfully.");

}


if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        initializeMailGuard
    );

} else {

    initializeMailGuard();

}
