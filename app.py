
from flask import Flask, render_template, request, jsonify
import datetime

app = Flask(__name__)

def triage_rules(answers):
    # Simplified rule-based engine
    flags = []
    score = {
        'Bacterial conjunctivitis': 0,
        'Allergic conjunctivitis': 0,
        'Corneal abrasion/keratitis': 0,
        'Acute angle-closure glaucoma': 0,
        'Episcleritis/scleritis': 0,
        'Traumatic injury/globe rupture': 0
    }

    pain = answers.get("pain","none")
    photophobia = answers.get("photophobia", False)
    vision = answers.get("vision_change","none")
    discharge = answers.get("discharge","none")
    contact_lens = answers.get("contact_lens", False)
    trauma = answers.get("trauma", False)
    itching = answers.get("itching", False)
    halos = answers.get("halos", False)
    laterality = answers.get("laterality","one")

    # Urgent/Red flag rules
    if (pain in ["severe","moderate"]) and (photophobia or vision != "none"):
        flags.append("URGENT: severe pain with photophobia or vision change → consider keratitis, uveitis, or angle-closure. Urgent ophthalmology referral advised.")
    if contact_lens and (pain != "none" or vision != "none" or discharge != "none"):
        flags.append("URGENT: contact-lens wearer with symptoms → possible microbial keratitis; urgent evaluation required.")
    if trauma:
        flags.append("URGENT: recent ocular trauma → evaluate immediately for globe injury, hyphema, or foreign body.")
    if halos and pain == "severe" and vision != "none":
        flags.append("URGENT: symptoms (halos + severe pain + vision change) may suggest acute angle-closure glaucoma.")

    # Scoring rules (simple heuristics)
    if discharge == "purulent":
        score['Bacterial conjunctivitis'] += 3
    if discharge == "mucoid":
        score['Bacterial conjunctivitis'] += 1
        score['Allergic conjunctivitis'] += 1
    if discharge == "watery":
        score['Allergic conjunctivitis'] += 2
    if itching:
        score['Allergic conjunctivitis'] += 3
    if answers.get("foreign_body_sensation", False) or photophobia or (pain in ["moderate","severe"] and discharge == "none"):
        score['Corneal abrasion/keratitis'] += 3
    if contact_lens:
        score['Corneal abrasion/keratitis'] += 2
    if pain == "severe" and halos and vision != "none":
        score['Acute angle-closure glaucoma'] += 4
    if pain == "mild" and laterality == "one" and not discharge and not itching:
        score['Episcleritis/scleritis'] += 1
    if trauma:
        score['Traumatic injury/globe rupture'] += 4

    # Prepare ranked list
    ranked = sorted(score.items(), key=lambda x: x[1], reverse=True)
    top = [ {"diagnosis": d, "score": s} for d,s in ranked if s>0 ][:4]
    # Add confidence level heuristic
    for item in top:
        if item["score"] >= 4:
            item["confidence"] = "High"
        elif item["score"] >= 2:
            item["confidence"] = "Moderate"
        else:
            item["confidence"] = "Low"

    return {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "flags": flags,
        "top": top,
        "all_scores": score
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/triage", methods=["POST"])
def triage():
    data = request.json or {}
    answers = data.get("answers", {})
    result = triage_rules(answers)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
