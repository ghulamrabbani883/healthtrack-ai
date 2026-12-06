# HealthTrack AI

An experimental symptom-based health condition suggestion application powered by machine learning.

HealthTrack AI allows users to select symptoms and receive three candidate health conditions ranked by model scores. It combines a synthetic dataset, a scikit-learn classification model, a FastAPI backend, and a React frontend.


## Features

- Interactive symptom selection with search and multi-select support.
- Machine learning-based condition suggestions.
- Top three candidate conditions with model scores.
- Downloadable JSON copy of each result and automatic local prediction history.
- REST API built with FastAPI.
- SQLite persistence for prediction history.
- Backend health and model availability checks.
- Input validation and graceful prediction failure handling.
- Safety guard for selected potentially urgent symptoms.
- Automated backend and frontend tests.

## Architecture

```mermaid
flowchart TD
    A[User] --> B[React + TypeScript Frontend]
    B --> C[FastAPI REST API]
    C --> D[Prediction Service]
    D --> E[Symptom Encoder]
    E --> F[Logistic Regression Model]
    F --> G[Top 3 Candidate Conditions]
    G --> C
    C --> B
    C --> H[SQLite Database]
    H --> I[Prediction History]
    I --> B
```

### Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS |
| API | Python, FastAPI, Pydantic |
| Machine Learning | scikit-learn, Logistic Regression |
| Data Processing | pandas, NumPy |
| Feature Encoding | MultiLabelBinarizer |
| Model Persistence | Joblib |
| Database | SQLite |
| Backend Testing | pytest |
| Frontend Testing | Vitest, React Testing Library |
| Code Quality | Ruff, ESLint |

## Project Structure

```text
healthtrack-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── ml/
│   ├── data/
│   │   ├── symptom_vocabulary.json
│   │   └── symptoms_dataset.csv
│   ├── models/
│   │   ├── healthtrack_model.joblib
│   │   └── evaluation_metrics.json
│   ├── training/
│   │   ├── generate_dataset.py
│   │   ├── validate_dataset.py
│   │   └── train_model.py
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── test/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── .env.example
│   └── package.json
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12 or compatible Python version.
- Node.js and npm.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/ghulamrabbani883/healthtrack-ai.git
cd healthtrack-ai
```

### 2. Set up the backend

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment.

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

The API will be available at:

- API root: http://localhost:8000/
- Swagger documentation: http://localhost:8000/docs
- Health endpoint: http://localhost:8000/api/v1/health

The trained model artifact is included in the repository, so model training is not required to start the application.

### 3. Set up the frontend

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create the environment file:

```bash
cp .env.example .env
```

The default configuration is:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

Start the development server:

```bash
npm run dev
```

Open http://localhost:5173 in your browser.

## Dataset and Model Development

### Synthetic Dataset

The project includes a synthetic dataset containing:

- 1,200 symptom-condition records.
- 20 condition classes.
- 40 unique symptoms.
- 60 records per condition.

The dataset is generated from predefined synthetic symptom profiles. These profiles are intended for demonstrating machine learning workflows and do not represent clinically validated medical associations.

### Generate the Dataset

From the backend directory:

```bash
python training/generate_dataset.py
```

### Validate the Dataset

```bash
python training/validate_dataset.py
```

The validation process checks:

- Required columns and missing values.
- Minimum symptom count per record.
- Duplicate symptoms.
- Unknown symptoms.
- Duplicate symptom-condition records.
- Condition class distribution.

### Train the Model

```bash
python training/train_model.py
```

The training pipeline performs the following steps:

1. Loads and validates the dataset.
2. Separates symptom combinations and condition labels.
3. Splits the data into training and testing sets using stratified sampling.
4. Converts multi-symptom inputs into binary feature vectors using `MultiLabelBinarizer`.
5. Trains a multiclass Logistic Regression classifier.
6. Evaluates the classifier on the held-out test set.
7. Saves the model bundle and evaluation metrics.

The saved model bundle contains the feature encoder, classifier, model version, training timestamp, symptom vocabulary, condition labels, and evaluation metrics.

### Model Evaluation

The current trained model produced the following results:

| Metric | Result |
|---|---:|
| Accuracy | 87.50% |
| Macro Precision | 87.77% |
| Macro Recall | 87.50% |
| Macro F1-score | 87.34% |
| Weighted F1-score | 87.34% |
| Training Samples | 960 |
| Testing Samples | 240 |
| Condition Classes | 20 |
| Symptom Features | 40 |

These results measure performance on a held-out portion of the synthetic dataset. They do not demonstrate real-world clinical accuracy or generalization to actual patients.

The model returns the top three candidate classes using its `predict_proba` scores. These scores are not calibrated medical probabilities or estimates of an individual's likelihood of having a condition.

## API Reference

All application endpoints are prefixed with `/api/v1`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend and model health |
| GET | `/symptoms` | Retrieve available symptoms |
| POST | `/predict` | Generate condition suggestions |
| GET | `/history` | Retrieve saved prediction history |

### 1. Health Check

```http
GET /api/v1/health
```

Reports whether the backend is running and the prediction model is loaded.

### 2. Get Available Symptoms

```http
GET /api/v1/symptoms
```

Returns the available symptom vocabulary.

### 3. Generate a Prediction

```http
POST /api/v1/predict
Content-Type: application/json
```

Example request:

```json
{
  "symptoms": [
    "fever",
    "cough",
    "fatigue"
  ]
}
```

Example response:

```json
{
  "id": 1,
  "symptoms": [
    "fever",
    "cough",
    "fatigue"
  ],
  "predictions": [
    {
      "condition": "Influenza",
      "score": 0.82
    },
    {
      "condition": "Common Cold",
      "score": 0.12
    },
    {
      "condition": "Bronchitis",
      "score": 0.06
    }
  ],
  "created_at": "2026-12-06T10:00:00",
  "disclaimer": "Experimental results. Not a diagnosis."
}
```

The example values are illustrative, not a guaranteed prediction.

Submitting an empty symptom list returns HTTP 422 with:

```json
{
  "detail": "Please enter at least one symptom"
}
```

If prediction processing fails, the API returns a graceful error:

```json
{
  "detail": "Unable to predict conditions at this time"
}
```

### 4. Retrieve Prediction History

```http
GET /api/v1/history?limit=10&offset=0
```

Returns saved predictions, ordered with the newest entries first.

- `limit`: Number of records to retrieve (1–100).
- `offset`: Number of records to skip (0 or greater).

Prediction history is stored in a local SQLite database. This prototype does not implement user accounts or private per-user history.

## Testing

### Backend Tests

From the backend directory:

```bash
python -m pytest -v
```

The backend test suite covers:

- Dataset validation.
- Prediction service behavior.
- API input validation.
- Successful prediction requests.
- Prediction failure handling.
- Database persistence and pagination.
- Prediction history.
- Application startup when the model is unavailable.

### Frontend Tests

From the frontend directory:

```bash
npm run test:run
```

Run ESLint:

```bash
npm run lint
```

Create a production build:

```bash
npm run build
```

## Limitations and Safety

- Training data is synthetic, not collected from real patients.
- Symptom-condition associations are illustrative rather than medically established.
- Model scores are not clinically validated or calibrated probabilities.
- The classifier does not account for age, medical history, medications, examination findings, or other clinical context.
- The urgent-symptom guard is a limited precaution, not a comprehensive emergency detection system.
- Prediction history is stored locally without user authentication or per-user isolation.

For medical concerns, consult a qualified healthcare professional. If symptoms are severe, sudden, or worsening, seek urgent medical care rather than relying on this application.

## AI Usage Disclosure

- **Tool:** OpenAI ChatGPT.
- **Used for:** Project planning, architecture and technology decisions, synthetic dataset design and generation, machine learning implementation, backend API development, frontend implementation, error handling, testing, debugging, documentation, and code review.
- **Verification:** I reviewed and tested the generated and modified code, validated the dataset and model training pipeline, and verified the application through automated backend and frontend tests, frontend linting, and a production build. All reported checks passed.
- **Human oversight:** I made the project decisions, reviewed the implementation, evaluated the results, and verified the application behavior. AI assistance was used as a development aid, not as a replacement for testing or engineering judgment.
- **Limitations:** The dataset is synthetic, and the model outputs are experimental and not clinically validated. The application is intended for educational purposes only, not medical diagnosis.
