from flask import Flask, render_template, request
from textblob import TextBlob
import matplotlib.pyplot as plt
import io, base64
import pandas as pd

app = Flask(__name__)

# -------------------------------
# Sentiment Function
# -------------------------------
def get_sentiment(text):
    analysis = TextBlob(text)
    if analysis.sentiment.polarity > 0:
        return "POSITIVE"
    elif analysis.sentiment.polarity < 0:
        return "NEGATIVE"
    else:
        return "NEUTRAL"

# -------------------------------
# Issue Detection
# -------------------------------
issues_keywords = ["bad", "delay", "slow", "refund", "poor", "late"]

def detect_issues(text):
    found = []
    for word in issues_keywords:
        if word in text.lower():
            found.append(word)
    return found

# -------------------------------
# Main Route
# -------------------------------
@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    chart = None
    issues_summary = None
    insight = None

    if request.method == "POST":
        text = request.form.get("review", "")

        if text.strip() != "":
            reviews = [r.strip() for r in text.split(",")]

            sentiments = []
            issues_list = []

            for r in reviews:
                s = get_sentiment(r)
                sentiments.append(s)

                issues = detect_issues(r)
                issues_list.extend(issues)

            # -------------------------------
            # Count sentiments
            # -------------------------------
            pos = sentiments.count("POSITIVE")
            neg = sentiments.count("NEGATIVE")
            neu = sentiments.count("NEUTRAL")

            result = f"Positive: {pos}, Negative: {neg}, Neutral: {neu}"

            # -------------------------------
            # Insight (business logic)
            # -------------------------------
            if pos > neg:
                insight = "Overall customer sentiment is positive."
            elif neg > pos:
                insight = "Customer dissatisfaction detected. Improvements needed."
            else:
                insight = "Mixed feedback from customers."

            # -------------------------------
            # Chart
            # -------------------------------
            plt.figure()
            plt.bar(["Positive", "Negative", "Neutral"], [pos, neg, neu])

            img = io.BytesIO()
            plt.savefig(img, format='png')
            img.seek(0)
            chart = base64.b64encode(img.getvalue()).decode()
            plt.close()

            # -------------------------------
            # Issues summary
            # -------------------------------
            if issues_list:
                issues_summary = ", ".join(set(issues_list))
            else:
                issues_summary = "No major issues detected"

            # -------------------------------
            # Save results
            # -------------------------------
            df = pd.DataFrame({
                "Review": reviews,
                "Sentiment": sentiments
            })
            df.to_csv("results.csv", index=False)

    return render_template(
        "index.html",
        result=result,
        chart=chart,
        issues=issues_summary,
        insight=insight
    )

if __name__ == "__main__":
    app.run(debug=True)