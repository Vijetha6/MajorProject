# MedInfo
Developed an AI-based system to identify medicines from images and automatically extract the medicine name and expiry date using OCR and machine learning techniques. 
The system applies image preprocessing and object detection methods to handle variations in lighting, orientation, and packaging design, ensuring accurate recognition in real-world conditions. 
It also integrates information validation and provides bilingual output (English and Kannada) to enhance usability and accessibility for regional users. 
verall, the project focuses on improving healthcare safety by reducing manual errors in medicine verification and promoting safer medication practices.

## Medicine image archive for future training

Images submitted to the medicine scanner are copied to `training_data/images/`, separately from temporary uploads that are cleaned up. The original filename, SHA-256 hash, OCR text, scan status, and extracted medicine details are recorded in the `training_images` table in `medicine_inventory.db`. The `verified_label` field is left empty so OCR/AI suggestions are not mistaken for reviewed training labels. The archive is private (not served as static files) and ignored by Git; back up this folder and the database separately if you need to preserve the dataset. Do not upload patient-identifiable images.

## Role-based sign-in

The Doctor and Medical Staff dashboards use separate IDs and passwords read from the ignored `.env` file. Passwords are compared on the Flask backend and are never rendered into frontend code:

```text
FLASK_SECRET_KEY=<a random secret>
DOCTOR_ID=<doctor login ID>
DOCTOR_PASSWORD=<doctor development password>
STAFF_ID=<medical staff login ID>
STAFF_PASSWORD=<medical staff development password>
EXPIRY_WARNING_DAYS=7
TWILIO_ACCOUNT_SID=<Twilio account SID>
TWILIO_AUTH_TOKEN=<Twilio auth token>
TWILIO_PHONE_NUMBER=<Twilio sender number>
```

Use a unique random Flask secret, and use non-demo passwords outside local development. Set `SESSION_COOKIE_SECURE=true` when serving the application over HTTPS. Local HTTP development leaves this setting false. Start the application with `python app.py`.

Prescription PDFs contain a QR code that links to the Drive PDF when upload succeeds; otherwise, the QR uses a seven-day signed application URL. Set `APPLICATION_BASE_URL` or `PUBLIC_BASE_URL` to the public application URL behind a reverse proxy; Render's `RENDER_EXTERNAL_URL` is used as a fallback. Locally generated QR links use the clinic computer's detected LAN IP when opened through `localhost`, so they work only on the same network unless a public tunnel is configured. Set a stable `FLASK_SECRET_KEY` in Render to keep signed fallback links valid across restarts.

When deploying to Render, configure `GOOGLE_DRIVE_TOKEN_JSON` with an authorized-user OAuth token JSON value. You can serialize the existing local token with `python -c "import pickle; print(pickle.load(open('token.pickle','rb')).to_json())"` and set the output as a secret environment variable in Render; never commit or share that output. This avoids the browser-based OAuth flow, which cannot complete on a headless server. After uploading the PDF, the app updates the same Drive file with a QR code pointing to that Drive URL, then sends the Drive URL by SMS. If Drive upload fails on Render, the app does not send an SMS with a temporary local link; it reports the failure instead. Drive files are shared with anyone who has the link, so treat these links as private. On Render without persistent storage, the fallback application link may stop working after a restart; configure persistent storage or ensure Drive upload succeeds.

### Render deployment with Tesseract

The application needs the Tesseract executable in addition to the `pytesseract` Python package. Deploy with the repository's `Dockerfile` and set Render's runtime to **Docker**; the image installs `tesseract-ocr` and the OpenCV system libraries. EasyOCR/PyTorch is disabled by default on Render to fit its 512 MB instance; Tesseract is used for OCR instead. Set `ENABLE_EASYOCR=true` only on an instance with enough memory. The `.dockerignore` file prevents local credentials, databases, uploads, and generated patient PDFs from being copied into the image.

The Medical Staff expiry monitor warns about medicines expiring within `EXPIRY_WARNING_DAYS` days (default: 7). When the staff dashboard loads, it also checks the existing inventory for expired medicines and displays a dismissible alert with stock and location details. Dismissing the popup leaves expired entries available in Expiry Alerts. The staff-only expiring-medicines API also accepts a `days` query parameter to override the threshold for an individual request.

## Doctor patient records and e-prescriptions

Authenticated Doctors can search patients by Patient ID or mobile number, register a new patient, review visit history, confirm which historical medicines are currently being taken, and save a new visit with an e-prescription PDF. Each visit stores its own medicines and is linked to the permanent Patient ID and the authenticated Doctor ID. Updating a patient's mobile number does not change the Patient ID or detach prior visits. Medical Staff and public users cannot access these records.

Patient and prescription data is kept in the separate `doctor_records.db`; the medicine inventory remains in `medicine_inventory.db`. The Doctor database enforces SQLite foreign keys and transaction-scoped writes. It is local runtime data and is excluded from Git. Back up `doctor_records.db` before any future schema migration or database maintenance.

The project currently has no verified medicine-interaction knowledge base or RAG implementation. The Doctor workflow exposes an explicit integration point and reports interaction analysis as unavailable until a verified source is configured. An unavailable analysis is not a finding that no interaction exists; the Doctor must make the clinical decision.
