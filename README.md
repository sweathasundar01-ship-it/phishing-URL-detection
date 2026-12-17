PhishLens — Phishing URL Detection System

1. Project Overview

PhishLens is a machine learning-based phishing URL detection system that uses a Random Forest classifier to analyze URL characteristics and classify URLs as potentially phishing or legitimate.

The project provides a web-based dashboard developed using Streamlit, allowing users to enter a URL and view the model's prediction and estimated confidence.

2. Objectives

- Detect potentially suspicious URLs using machine learning.
- Classify URLs as PHISHING or LEGITIMATE.
- Extract URL-based features for prediction.
- Display predictions and estimated confidence through a web dashboard.
- Provide a simple and user-friendly interface for URL analysis.

3. Technologies Used

- Python
- Streamlit
- Pandas
- NumPy (dependency used by the Python data-processing stack)
- Scikit-learn
- Joblib
- HTML and CSS for dashboard styling
- GitHub for source-code hosting
- Streamlit Community Cloud for deployment

4. Machine Learning Model

The project uses a Random Forest classifier trained on phishing URL data.

The URL-only model uses nine features:

1. IP address usage
2. URL length
3. URL shortening service usage
4. At symbol (`@`) presence
5. Double-slash redirection pattern
6. Prefix or suffix containing a hyphen
7. Number of subdomains
8. Port information
9. HTTPS token pattern

The extracted features are passed to the trained model to generate a prediction.

Label mapping used by the project:
- `-1` = PHISHING
- `1` = LEGITIMATE

5. Dataset

The project uses a cleaned phishing URL dataset containing URL-related features and classification labels.

The dataset was prepared for model training and evaluation. The URL-only model uses the nine selected features listed above.

6. Project Structure

```text
Phishing URL Detection/
├── dataset/
│   └── phishingdata_clean.csv
├── models/
│   └── url_only_model.joblib
├── src/
│   ├── app.py
│   ├── url_analyzer.py
│   ├── train_url_model.py
│   ├── train_model.py
│   └── prepare_dataset.py
├── requirements.txt
└── README.md
```

7. Installation and Setup

Prerequisites

- Python installed on Windows
- GitHub account (for hosting and deployment)
- Internet connection for installing dependencies

Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd "Phishing URL Detection"
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the actual repository URL.

Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Step 3: Activate the Environment (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the Python executable directly in the following steps.

Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

Step 5: Run the Application

```bash
python -m streamlit run src/app.py
```

Open the local URL displayed in the terminal to access the dashboard.

8. How to Use PhishLens

1. Open the PhishLens dashboard.
2. Enter a URL in the input field.
3. Click the ANALYSE URL button.
4. View the predicted classification.
5. Review the model-estimated confidence percentage.
6. Repeat with other URLs as needed.

9. Deployment

PhishLens can be deployed using Streamlit Community Cloud by connecting the GitHub repository and selecting `src/app.py` as the main application file.

Before deployment, verify that the required model file is included and that all dependencies are listed in `requirements.txt`. Keep secrets and credentials out of the repository.

10. Limitations

- The system predicts based on URL-derived features.
- It does not independently verify the live reputation or content of a website.
- The confidence percentage is a model estimate, not a guarantee that a URL is safe.
- Predictions may be incorrect, including for newly created or previously unseen URLs.

11. Future Enhancements

- Integration with trusted phishing intelligence services.
- Improved model evaluation and feature engineering.
- Enhanced scan history and reporting.
- Additional URL validation and security checks.

Disclaimer:

PhishLens is an educational project developed for phishing URL analysis. Its predictions should not be treated as a definitive security verdict. Always verify suspicious links using trusted security resources.
