from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
import google.generativeai as genai

app = Flask(__name__)

# 🔑 Configure Gemini API
genai.configure(api_key="AIzaSyCCAY8rrFNFH9yOiQM-GLgrr70KcqpciOc")

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sparks.db'
db = SQLAlchemy(app)

# Database Model
class Spark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    idea = db.Column(db.String(300), nullable=False)
    language = db.Column(db.String(50), nullable=False)
    code = db.Column(db.Text, nullable=False)

with app.app_context():
    db.create_all()

@app.route("/", methods=["GET", "POST"])
def index():
    code = None
    idea = ""
    language = ""

    if request.method == "POST":
        idea = request.form["idea"]
        language = request.form["language"]

        try:
            # 🧠 Use Gemini to generate code
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"Write {language} code for this idea: {idea}. Only return code, no explanation."
            response = model.generate_content(prompt)
            code = response.text.strip()

            # Save to DB
            spark = Spark(idea=idea, language=language, code=code)
            db.session.add(spark)
            db.session.commit()

        except Exception as e:
            code = f"⚠️ Error: {e}"

    return render_template("index.html", code=code, idea=idea, language=language)

@app.route("/history")
def history():
    sparks = Spark.query.all()
    return render_template("history.html", sparks=sparks)

if __name__ == "__main__":
    app.run(debug=True)
