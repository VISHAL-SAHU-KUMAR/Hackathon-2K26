async function postJson(url, payload) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
    });
    return response.json();
}

async function getJson(url) {
    const response = await fetch(url);
    return response.json();
}

function formatJson(value) {
    return JSON.stringify(value, null, 2);
}

function formatDateTime(value) {
    if (!value) {
        return "-";
    }

    const date = new Date(value);
    if (Number.isNaN(date.getTime())) {
        return value;
    }

    return date.toLocaleString("en-IN", {
        dateStyle: "medium",
        timeStyle: "short",
    });
}

function toTitleCase(value) {
    return String(value || "")
        .replace(/_/g, " ")
        .replace(/\b\w/g, (char) => char.toUpperCase());
}

function renderHealthLog(log) {
    if (!log || !Object.keys(log).length) {
        return "No health data yet.";
    }

    const riskLevel = toTitleCase(log.risk_level || "low");
    const symptoms = log.symptoms || "No symptoms added";
    const notes = log.notes || "No notes added";

    return `
        <div class="health-log-header">
            <div>
                <p class="eyebrow">Patient Update</p>
                <h3>${riskLevel} Risk</h3>
            </div>
            <span class="health-badge">${log.risk_score ?? 0}/100</span>
        </div>

        <div class="health-grid">
            <div class="health-item">
                <span class="health-label">Adherence</span>
                <strong>${log.adherence_score ?? "-"}%</strong>
            </div>
            <div class="health-item">
                <span class="health-label">Temperature</span>
                <strong>${log.temperature_f ?? "-"} F</strong>
            </div>
            <div class="health-item">
                <span class="health-label">Blood Pressure</span>
                <strong>${log.bp_systolic ?? "-"} / ${log.bp_diastolic ?? "-"}</strong>
            </div>
            <div class="health-item">
                <span class="health-label">Sugar</span>
                <strong>${log.sugar_level ?? "-"}</strong>
            </div>
            <div class="health-item">
                <span class="health-label">Mood</span>
                <strong>${toTitleCase(log.mood || "-")}</strong>
            </div>
            <div class="health-item">
                <span class="health-label">Logged At</span>
                <strong>${formatDateTime(log.logged_at)}</strong>
            </div>
        </div>

        <div class="health-detail">
            <span class="health-label">Symptoms</span>
            <p>${symptoms}</p>
        </div>

        <div class="health-detail">
            <span class="health-label">Notes</span>
            <p>${notes}</p>
        </div>
    `;
}

function speakText(text, lang = "en-IN") {
    if (!("speechSynthesis" in window)) {
        return false;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = lang;
    window.speechSynthesis.speak(utterance);
    return true;
}

function createTable(columns, rows) {
    if (!rows.length) {
        return "<p class=\"meta\">No records yet.</p>";
    }

    const head = columns.map((column) => `<th>${column.label}</th>`).join("");
    const body = rows
        .map(
            (row) =>
                `<tr>${columns.map((column) => `<td>${row[column.key] ?? "-"}</td>`).join("")}</tr>`,
        )
        .join("");

    return `<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`;
}

function currentPatientId() {
    const input = document.getElementById("patient-id");
    return input ? Number(input.value || 2) : 2;
}

function selectedMedicationId() {
    const select = document.getElementById("medication-select");
    return select ? Number(select.value || 0) : 0;
}

async function loadMedicationOptions() {
    const cards = document.getElementById("medication-cards");
    const select = document.getElementById("medication-select");
    if (!cards || !select) {
        return;
    }

    const userId = currentPatientId();
    const result = await getJson(`/patient/medications?user_id=${userId}`);
    const medications = result.medications || [];

    select.innerHTML = medications
        .map(
            (medication) =>
                `<option value="${medication.id}">${medication.name} - ${medication.reminder_time}</option>`,
        )
        .join("");

    cards.innerHTML = (result.reminders || [])
        .map(
            (reminder) => `
                <div class="reminder-card">
                    <strong>${reminder.title}</strong>
                    <div>${reminder.time}</div>
                    <div>${reminder.dosage} - ${reminder.frequency}</div>
                    <div>${reminder.instructions}</div>
                </div>
            `,
        )
        .join("");

    if (!cards.innerHTML.trim()) {
        cards.innerHTML = "<p class=\"meta\">No medicines added yet.</p>";
    }
}

async function submitMedicationConfirmation(status, voiceText = "") {
    const medicationId = selectedMedicationId();
    const voiceStatus = document.getElementById("voice-status");

    if (!medicationId) {
        voiceStatus.textContent = "Add a medicine first, then confirm it.";
        return;
    }

    const payload = {
        user_id: currentPatientId(),
        medication_id: medicationId,
        status,
        voice_text: voiceText,
    };
    const result = await postJson("/confirm_medication", payload);
    voiceStatus.textContent = formatJson(result);
}

async function startVoiceConfirmation() {
    const output = document.getElementById("voice-status");
    const select = document.getElementById("medication-select");
    if (!select || !select.options.length) {
        output.textContent = "Please add or refresh medicines before using voice confirmation.";
        return;
    }

    const selectedLabel = select.options[select.selectedIndex].text;
    const prompt = `Namaste. Did you take ${selectedLabel}? Please say yes or no.`;
    output.textContent = prompt;
    speakText(prompt, "hi-IN");

    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
        output.textContent = `${prompt}\n\nSpeech recognition is not supported in this browser.`;
        return;
    }

    const recognition = new Recognition();
    recognition.lang = "hi-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onresult = async (event) => {
        const transcript = event.results[0][0].transcript;
        const intentResult = await postJson("/ai/voice/confirm-intent", { text: transcript });

        if (intentResult.success) {
            await submitMedicationConfirmation(intentResult.status, transcript);
        } else {
            output.textContent = `${transcript}\n\n${intentResult.message}`;
        }
    };

    recognition.onerror = () => {
        output.textContent = "Voice capture failed. Try again or use the Yes/No buttons.";
    };

    recognition.start();
}

async function loadDashboard() {
    const patientIdInput = document.getElementById("dashboard-patient-id");
    if (!patientIdInput) {
        return;
    }

    const patientId = Number(patientIdInput.value || 2);
    const result = await getJson(`/caregiver/dashboard-data/${patientId}`);
    if (!result.success) {
        return;
    }

    const patient = result.patient || {};
    const latestLog = result.latest_log || {};
    const alerts = result.alerts || [];
    const sosEvents = result.sos_events || [];

    document.getElementById("patient-name").textContent = patient.full_name || "Unknown patient";
    document.getElementById("patient-language").textContent = `Language: ${patient.preferred_language || "-"}`;
    document.getElementById("risk-score").textContent = latestLog.risk_score ?? 0;
    document.getElementById("risk-level").textContent = `${latestLog.risk_level || "low"} risk`;
    document.getElementById("missed-streak").textContent = result.missed_streak ?? 0;
    document.getElementById("alert-count").textContent = alerts.length;

    const summary = document.getElementById("status-summary");
    summary.innerHTML = (result.status_summary || [])
        .map((item) => `<li>${item}</li>`)
        .join("");

    document.getElementById("latest-log").innerHTML = renderHealthLog(latestLog);
    document.getElementById("sos-summary").textContent = sosEvents.length
        ? formatJson(sosEvents[0])
        : "No SOS triggered.";

    document.getElementById("medication-table").innerHTML = createTable(
        [
            { key: "name", label: "Medicine" },
            { key: "dosage", label: "Dosage" },
            { key: "frequency", label: "Frequency" },
            { key: "reminder_time", label: "Time" },
        ],
        result.medications || [],
    );

    document.getElementById("confirmation-table").innerHTML = createTable(
        [
            { key: "status", label: "Status" },
            { key: "confirmation_mode", label: "Mode" },
            { key: "voice_text", label: "Voice Text" },
            { key: "confirmed_at", label: "Confirmed At" },
        ],
        result.confirmations || [],
    );

    document.getElementById("alert-table").innerHTML = createTable(
        [
            { key: "severity", label: "Severity" },
            { key: "title", label: "Title" },
            { key: "message", label: "Message" },
            { key: "created_at", label: "Time" },
        ],
        alerts,
    );
}

async function triggerSos() {
    const resultBox = document.getElementById("sos-result");
    const payload = {
        user_id: currentPatientId(),
        note: "SOS from elderly app",
    };

    if ("geolocation" in navigator) {
        navigator.geolocation.getCurrentPosition(
            async (position) => {
                payload.latitude = position.coords.latitude;
                payload.longitude = position.coords.longitude;
                const result = await postJson("/sos", payload);
                resultBox.textContent = formatJson(result);
            },
            async () => {
                const result = await postJson("/sos", payload);
                resultBox.textContent = formatJson(result);
            },
        );
        return;
    }

    const result = await postJson("/sos", payload);
    resultBox.textContent = formatJson(result);
}

const loginForm = document.getElementById("login-form");
if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(loginForm);
        const payload = Object.fromEntries(formData.entries());
        const result = await postJson("/login", payload);
        document.getElementById("login-result").textContent = formatJson(result);
    });
}

const symptomForm = document.getElementById("symptom-form");
if (symptomForm) {
    symptomForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(symptomForm);
        const payload = Object.fromEntries(formData.entries());
        payload.user_id = currentPatientId();
        const result = await postJson("/add_symptoms", payload);
        document.getElementById("symptom-result").textContent = formatJson(result);
    });
}

const medicationForm = document.getElementById("medication-form");
if (medicationForm) {
    medicationForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(medicationForm);
        const payload = Object.fromEntries(formData.entries());
        payload.user_id = currentPatientId();
        const result = await postJson("/add_medication", payload);
        document.getElementById("medication-result").textContent = formatJson(result);
        medicationForm.reset();
        await loadMedicationOptions();
    });
}

const refreshMedications = document.getElementById("refresh-medications");
if (refreshMedications) {
    refreshMedications.addEventListener("click", loadMedicationOptions);
    loadMedicationOptions();
}

const speakReminderButton = document.getElementById("speak-reminder");
if (speakReminderButton) {
    speakReminderButton.addEventListener("click", () => {
        const select = document.getElementById("medication-select");
        const output = document.getElementById("voice-status");
        if (!select || !select.options.length) {
            output.textContent = "No medicine selected.";
            return;
        }

        const prompt = `Namaste. Did you take ${select.options[select.selectedIndex].text}? Please say yes or no.`;
        output.textContent = prompt;
        speakText(prompt, "hi-IN");
    });
}

const markTakenButton = document.getElementById("mark-taken");
if (markTakenButton) {
    markTakenButton.addEventListener("click", () => submitMedicationConfirmation("taken"));
}

const markMissedButton = document.getElementById("mark-missed");
if (markMissedButton) {
    markMissedButton.addEventListener("click", () => submitMedicationConfirmation("missed"));
}

const voiceConfirmationButton = document.getElementById("start-voice-confirmation");
if (voiceConfirmationButton) {
    voiceConfirmationButton.addEventListener("click", startVoiceConfirmation);
}

const sosButton = document.getElementById("trigger-sos");
if (sosButton) {
    sosButton.addEventListener("click", triggerSos);
}

const loadDashboardButton = document.getElementById("load-dashboard");
if (loadDashboardButton) {
    loadDashboardButton.addEventListener("click", loadDashboard);
    loadDashboard();
}

const patientIdInput = document.getElementById("patient-id");
if (patientIdInput) {
    patientIdInput.addEventListener("change", loadMedicationOptions);
}

const medicationSelect = document.getElementById("medication-select");
if (medicationSelect) {
    medicationSelect.addEventListener("change", () => {
        const output = document.getElementById("voice-status");
        if (medicationSelect.options.length) {
            output.textContent = `Ready to confirm ${medicationSelect.options[medicationSelect.selectedIndex].text}.`;
        }
    });
}
