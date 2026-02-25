from flask import Flask, render_template, request, redirect, send_file
from config import Config
from models import db, Company
import re
import pandas as pd

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()

# Home Page
@app.route('/')
def index():
    companies = Company.query.all()
    return render_template('index.html', companies=companies)

# Add Company
@app.route('/add', methods=['GET', 'POST'])
def add_company():
    if request.method == 'POST':
        company_name = request.form['company_name']
        email = request.form['email']
        phone = request.form['phone']
        industry = request.form['industry']
        country = request.form['country']

        # Email validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return "Invalid Email Format"

        # Phone validation
        if not phone.isdigit() or len(phone) != 10:
            return "Phone must be 10 digits"

        new_company = Company(
            company_name=company_name,
            email=email,
            phone=phone,
            industry=industry,
            country=country
        )

        db.session.add(new_company)
        db.session.commit()
        return redirect('/')

    return render_template('add_company.html')

# Export to Excel
@app.route('/export')
def export():
    companies = Company.query.all()

    data = [{
        "Company Name": c.company_name,
        "Email": c.email,
        "Phone": c.phone,
        "Industry": c.industry,
        "Country": c.country
    } for c in companies]

    df = pd.DataFrame(data)
    file_path = "companies.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)