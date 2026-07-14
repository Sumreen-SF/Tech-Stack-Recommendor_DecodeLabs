# Tech Stack Recommender
**DecodeLabs AI Internship - Project 3 Capstone**

A content-based recommendation engine that maps a user's raw skills to the tech career paths they align with most closely, using **TF-IDF vectorization** and **Cosine Similarity** , no historical user data required.

---

## How it works (the IPO pipeline)

| Step | What happens | Where in code |
|---|---|---|
| **1. Ingestion** | User selects skills via the UI (min. 1, ideally 3+) | `templates/index.html`, `/recommend` route |
| **2. Scoring** | Skills + job descriptions are converted to TF-IDF vectors; cosine similarity is computed between the user vector and every job vector | `app.py` - `TfidfVectorizer`, `cosine_similarity` |
| **3. Sorting** | All 18 job roles are ranked by descending similarity score | `app.py` - `df.sort_values(...)` |
| **4. Filtering** | Only the Top-3 highest-scoring roles are returned | `app.py` - `ranked.head(top_n)` |

**Cold Start handling:** if none of the typed skills exist in the dataset's vocabulary, cosine similarity would mathematically return all zeros. The app detects this up front and falls back to a "trending roles" list instead of showing an empty or misleading result.

---

## Why Content-Based Filtering?

Recommendation systems split into two families:
- **Collaborative filtering** : relies on other users' behavior ("people like you also liked..."). Needs a large history of interactions.
- **Content-based filtering** : matches an item's own attributes to the user's stated interests. Works immediately, even for a brand-new user or a brand-new job role added to the dataset.

This project uses content-based filtering exclusively, which is why it works from the very first run with zero prior data.

---

## Project structure

```
tech_stack_recommender/
├── app.py                 # Flask backend + recommendation engine
├── raw_skills.csv          # Dataset: 18 job roles + their required skills
├── requirements.txt
├── templates/
│   └── index.html          # UI layout
└── static/
    ├── style.css            # Blueprint/schematic visual theme
    └── script.js            # Skill selection + pipeline animation + API calls
```

---

## Running it locally

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

---
## Live Site

🖇️: https://sumreen.pythonanywhere.com/

## The math, briefly

**TF-IDF** weights each skill by how often it appears in one job's profile (Term Frequency) divided by how common it is across *all* jobs (Inverse Document Frequency), so a rare, specific skill like "TensorFlow" carries more weight than a generic one like "Automation" that shows up everywhere.

**Cosine Similarity** measures the angle between the user's skill vector and each job's skill vector:

```
cos(θ) = (A · B) / (‖A‖ ‖B‖)
```

A score of 1 means perfect alignment; 0 means no shared characteristics. This is preferred over raw Euclidean distance because it's unaffected by how many total skills either party has listed, it only cares about *direction* (proportion of overlap), not magnitude.

---

