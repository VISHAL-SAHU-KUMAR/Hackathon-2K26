# Sanjeevani AI

Sanjeevani AI is a Flask-based hackathon project for elderly care support. This build uses:

- Backend: Flask + SQLite
- AI/ML: rule-based logic with optional `scikit-learn`
- Speech: browser speech APIs, with service hooks for Google Speech / Whisper
- Frontend: HTML + JavaScript
- Alerts: local alert center with optional Twilio integration

## Features

- Voice-based medication reminder flow
- Medication intake confirmation by button or voice
- Daily symptom tracking for fever, BP, sugar, mood, and notes
- AI health risk classification with `Low`, `Medium`, `High`
- Risk score from `0` to `100`
- Missed dose streak detection
- SOS emergency event capture with optional location
- Caregiver dashboard with medications, confirmations, alerts, and health logs

## Quick Start

1. Create a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the app:

   ```bash
   python app.py
   ```

4. Open `http://127.0.0.1:5000`.

## Seeded Demo Accounts

- Patient: `patient@sanjeevani.ai` / `demo1234`
- Caregiver: `caregiver@sanjeevani.ai` / `demo1234`

## Required API Endpoints

- `POST /login`
- `POST /add_medication`
- `POST /confirm_medication`
- `POST /add_symptoms`
- `GET /get_alerts`
- `POST /sos`

## Voice Demo Flow

1. Open `/elderly-app`.
2. Press `Speak Reminder` or `Reply by Voice`.
3. The browser asks: `Did you take your medicine?`
4. A reply such as `yes`, `haan`, `no`, or `nahi` is converted into `taken` or `missed`.
5. Missed confirmations raise alerts and increase the streak value on the dashboard.

## Optional Integrations

- `OPENAI_API_KEY` for future conversational assistant enhancements
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, `ALERT_TARGET_NUMBER` for SMS alerts
- `SPEECH_PROVIDER` for labeling Google Speech / Whisper provider usage in the service layer

## Notes

- The default database is a local SQLite file named `sanjeevani.db`.
- The app runs locally without external keys; optional services fall back to safe placeholders.
- Browser voice input depends on `SpeechRecognition` or `webkitSpeechRecognition` availability.
