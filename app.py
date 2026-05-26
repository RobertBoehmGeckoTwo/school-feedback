"""
School Feedback Form
Flask web app that serves a feedback form and submits data to Airtable.
"""

import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

TOKEN = os.getenv("AIRTABLE_TOKEN")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

TABLE_ID = "tbljbpkwDYRLt40px"


@app.errorhandler(413)
def too_large(e):
    return jsonify({"error": "Datei zu groß — maximal 4 MB."}), 413


@app.route("/")
def index():
    return render_template("form.html")


@app.route("/submit", methods=["POST"])
def submit():
    try:
        stationen = request.form.getlist("stationen")

        fields = {
            "Name": request.form.get("name", ""),
            "An welcher Schule haben Sie den Test durchgeführt?": request.form.get("schule", ""),
            "Mit welcher Klassenstufe haben Sie getestet?": request.form.get("klassenstufe", ""),
            "Wie viele Schüler haben am Test teilgenommen?": request.form.get("schueler", ""),
            "Welche Stationen haben Sie durchgeführt?": stationen,
            "Wie lange hat die Durchführung gedauert?": request.form.get("dauer", ""),
            "Wie viel Zeit haben Sie zur Vorbereitung benötigt?": request.form.get("vorbereitung", ""),
            "Wie verständlich waren die Materialien?": request.form.get("materialien", ""),
            "Wie waren die Reaktionen der Schüler?": request.form.get("reaktionen", ""),
            "Was hat gut funktioniert?": request.form.get("gut", ""),
            "Was war unklar?": request.form.get("unklar", ""),
            "Haben Sie sonstige Verbesserungsvorschläge?": request.form.get("vorschlaege", ""),
        }

        # Remove empty fields (but keep stationen even if empty list)
        fields = {k: v for k, v in fields.items() if v not in ("", None)}
        if "Welche Stationen haben Sie durchgeführt?" not in fields:
            fields["Welche Stationen haben Sie durchgeführt?"] = []

        resp = requests.post(
            f"https://api.airtable.com/v0/{BASE_ID}/{TABLE_ID}",
            headers=HEADERS,
            json={"fields": fields},
        )
        if not resp.ok:
            return jsonify({"error": f"Airtable-Fehler: {resp.text}"}), 500

        return jsonify({"success": True, "record_id": resp.json()["id"]})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
