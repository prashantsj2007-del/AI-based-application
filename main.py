from flask import Flask, render_template, request, redirect, session
from db import Base, engine, sessionlocal
import models
import PyPDF2
import json
import docx
from pypdf import PdfReader
from ai import analyze_resume

app = Flask(__name__)
app.secret_key="komal@0610"

Base.metadata.create_all(bind=engine)

#Home
@app.route("/")
def home():
  if "user" in session:
    return redirect("/dashboard")
  return redirect("/login")

#Signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
  db=sessionlocal()

  if request.method=="POST":
    email = request.form.get("email")
    password= request.form.get("password")

    existing_user= db.query(models.User).filter_by(email=email).first()
    if existing_user:
      return "User already exists"

    user = models.User(email=email, password=password)
    db.add(user)
    db.commit()

    return redirect("/login")

  return render_template("signup.html")

#Login
@app.route("/login", methods=["GET", "POST"])
def login():
  db=sessionlocal()

  if request.method=="POST":
    email=request.form.get("email")
    password=request.form.get("password")

    user= db.query(models.User).filter_by(email=email, password=password). first()

    if user:
      session["user"]= user.email
      return redirect("/dashboard")
    else:
      return "Invalid credentials"

  return render_template("login.html")

#dashboard
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
  if "user" not in session:
    return redirect("/login")

  result = None

  if request.method == "POST":
    user_goal= request.form.get("role")
    resume_text=request.form.get("resume")

    file = request.files.get("file")

    #file handeling
    if file and file.name != "":
      if file.filename.endswith(".pdf"):
        try:
          pdf_reader=PyPDF2.PdfReader(file)
          text=""
          for page in pdf_reader.pages:
            text+=page.extract_text() or ""
          resume_text= text
        except Exception as e:
          result= {"error" : f"pdf error: {e}"}

      elif file.filename.endswith(".docx"):
        try:
          doc=docx.document(file)
          text=""
          for para in doc.paragraphs:
            text+=para.text + "\n"
          resume_text=text
        except Exception as e:
          result = {"error" : f"docx error: {e}"}

    if resume_text and user_goal:
      try:
        result= analyze_resume(resume_text, user_goal)

        db= sessionlocal()
        user= db.query(models.User).filter_by(email=session["user"]).first()

        report=models.report(
          user_id= user.id,
          resume_text=resume_text,
          result= json.dumps(result)
        )

        db.add(report)
        db.commit()
      except Exception as e:
        import traceback
        traceback.print_exc()
        result= {"error" : f"AI error: {e}"}

  return render_template(
    "dashboard.html",
    user= session["user"],
    result = result
    )

#history
@app.route("/history")
def history():
  if "user" not in session:
    return redirect("/login")

  db= sessionlocal()
  user= db.query(models.User).filter_by(email=session["user"]).first()

  report = db.query(models.report).filter_by(user_id=user.id).all()

  #convert json string > dic
  pasred_reports=[]
  for r in report:
    try:
      pasred_result= json.loads(r.result)
    except:
      pasred_result=[]

    pasred_reports.append({
      "resume":r.resume_text,
      "result":pasred_result
    })

  return render_template("history.html", report=pasred_reports)

#logout
@app.route("/logout")
def logout():
  session.pop("user", None)
  return redirect("/login")


if __name__ == "__main__":
  app.run(debug=True)
