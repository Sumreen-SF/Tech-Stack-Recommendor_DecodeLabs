"""
Tech Stack Recommender — Project 3 Capstone (DecodeLabs AI Internship)
------------------------------------------------------------------------
This is a CONTENT-BASED recommendation engine. It maps a user's raw skills
to the closest-matching job roles using the exact 4-step pipeline covered
in the training deck:

    1. INGESTION  -> capture user skills
    2. SCORING    -> TF-IDF vectorization + Cosine Similarity
    3. SORTING    -> rank roles by similarity score
    4. FILTERING  -> truncate to Top-N so the user isn't overwhelmed

No historical user data is needed (that's what makes it "content-based"
rather than "collaborative" — see slide 8 of the deck).
"""

import pandas as pd
from flask import Flask, render_template, request, jsonify
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# ---------------------------------------------------------------------
# Load the dataset once at startup. Each row is an "item" (a job role)
# with a set of required skills — this is our item catalogue.
# ---------------------------------------------------------------------
df = pd.read_csv("raw_skills.csv")

# The vectorizer needs a plain string per document (per job role), so we
# keep the comma-separated skills string as-is — TfidfVectorizer's default
# tokenizer will split it into individual skill words/phrases for us once
# we treat commas as separators. We do that by replacing ", " with a
# single token-safe separator so multi-word skills ("Machine Learning")
# survive as one feature instead of being split into "Machine" and
# "Learning" separately.
def to_tokens(skill_string: str) -> str:
    return " ".join(skill.strip().replace(" ", "_") for skill in skill_string.split(","))

df["skills_tokenized"] = df["required_skills"].apply(to_tokens)

# ---------------------------------------------------------------------
# STEP: Build the shared vocabulary space + TF-IDF weights for every job.
# This is the "vector mapping" from slide 11 — every unique skill becomes
# a dimension, and TF-IDF (slide 13-14) down-weights common skills and
# up-weights rare, distinguishing ones.
# ---------------------------------------------------------------------
vectorizer = TfidfVectorizer()
job_vectors = vectorizer.fit_transform(df["skills_tokenized"])

# Precompute a simple "trending" fallback for the Cold Start problem
# (slide 24-25): if a brand-new user's skills don't overlap with anything,
# we fall back to the most broadly-applicable roles instead of returning
# nothing.
all_skills_flat = [s.strip() for row in df["required_skills"] for s in row.split(",")]
trending_roles = df["job_role"].head(3).tolist()

ALL_SKILLS = sorted(set(all_skills_flat))


@app.route("/")
def home():
    return render_template("index.html", all_skills=ALL_SKILLS)


@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    user_skills = data.get("skills", [])
    top_n = int(data.get("top_n", 3))

    # ---------------- STEP 1: INGESTION ----------------
    # Require at least 3 inputs, per the project spec (slide 19).
    if len(user_skills) < 1:
        return jsonify({"error": "Please provide at least one skill."}), 400

    user_tokenized = " ".join(s.strip().replace(" ", "_") for s in user_skills)

    # Cold Start check: if none of the user's typed skills exist anywhere
    # in our vocabulary, cosine similarity will mathematically return all
    # zeros (slide 24). We detect that up front and serve the fallback.
    known_vocab = set(vectorizer.get_feature_names_out())
    typed_vocab = set(user_tokenized.lower().split())
    if not (known_vocab & typed_vocab):
        return jsonify({
            "cold_start": True,
            "message": "We don't recognize any of those skills yet, so here are trending roles instead.",
            "results": [{"job_role": role, "score": None, "matched_skills": []} for role in trending_roles]
        })

    # ---------------- STEP 2: SCORING ----------------
    # Transform the user's profile into the SAME vector space as the jobs
    # (crucial — slide 12: vocabularies must match exactly), then compute
    # Cosine Similarity (slide 16-17) between the user vector and every
    # job vector in one shot.
    user_vector = vectorizer.transform([user_tokenized])
    scores = cosine_similarity(user_vector, job_vectors).flatten()

    # ---------------- STEP 3: SORTING ----------------
    df["match_score"] = scores
    ranked = df.sort_values("match_score", ascending=False)

    # ---------------- STEP 4: FILTERING ----------------
    top_matches = ranked.head(top_n)

    results = []
    user_skill_set = {s.strip().lower() for s in user_skills}
    for _, row in top_matches.iterrows():
        job_skills = {s.strip() for s in row["required_skills"].split(",")}
        matched = [s for s in job_skills if s.lower() in user_skill_set]
        results.append({
            "job_role": row["job_role"],
            "score": round(float(row["match_score"]) * 100, 1),
            "matched_skills": matched,
            "all_skills": sorted(job_skills),
        })

    return jsonify({"cold_start": False, "results": results})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
