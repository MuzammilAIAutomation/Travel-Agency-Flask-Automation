from flask import Flask, render_template, flash, redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, IntegerField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange
from flask_mail import Mail, Message
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import traceback

app = Flask(__name__)
app.config['SECRET_KEY'] = 'travel-agency-secret-key-123'

# --- EMAIL CONFIGURATION ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'muzammilalimemon38@gmail.com' 
app.config['MAIL_PASSWORD'] = 'jqam xgey xfwn gcad' 
app.config['MAIL_DEFAULT_SENDER'] = app.config['MAIL_USERNAME']

mail = Mail(app)

def save_to_google_sheet(data_list):
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
        client = gspread.authorize(creds)
        
        SHEET_ID = "1V654P3Yisav1a6b7uzzxH2K5hoZByjbn7xALN8liIQY"
        sheet = client.open_by_key(SHEET_ID).sheet1
        sheet.append_row(data_list)
        print("\n✅ SUCCESS: Added row to Google Sheet!")
        return True
    except Exception as e:
        print(f"\n❌ GOOGLE SHEET ERROR: {e}")
        return False

def send_confirmation_emails(user_email, full_name, phone, destination, departure_date, travelers_count, notes):
    try:
        msg_user = Message(
            subject=f"Travel Booking Confirmation - {destination}",
            recipients=[user_email]
        )
        msg_user.body = f"""Hi {full_name},

Thank you for reaching out! We have received your request for {destination}.

Summary:
- Departure Date: {departure_date}
- Number of Travelers: {travelers_count}

Our team will get in touch with you shortly at {phone}.

Best regards,
Travel Agency Team
"""
        mail.send(msg_user)

        # 2. Admin Alert Email
        msg_admin = Message(
            subject=f"🚨 New Lead Received: {full_name} ({destination})",
            recipients=[app.config['MAIL_USERNAME']]
        )
        msg_admin.body = f"""New Booking Inquiry Received!

Details:
- Name: {full_name}
- Email: {user_email}
- Phone: {phone}
- Destination: {destination}
- Date: {departure_date}
- Travelers: {travelers_count}
- Notes: {notes}
"""
        mail.send(msg_admin)
        print("✅ SUCCESS: Emails sent to Client & Admin!")
        return True
    except Exception as e:
        print(f"❌ EMAIL ERROR: {e}")
        return False

class TravelLeadForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=3, max=50)])
    email = StringField('Email Address', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])
    destination = SelectField('Destination', choices=[
        ('', 'Select a Destination'),
        ('Hunza Valley', 'Hunza Valley'),
        ('Skardu', 'Skardu'),
        ('Dubai', 'Dubai'),
        ('Turkey', 'Turkey'),
        ('Umrah Package', 'Umrah Package')
    ], validators=[DataRequired()])
    departure_date = StringField('Departure Date', validators=[DataRequired()])
    travelers_count = IntegerField('Number of Travelers', validators=[DataRequired(), NumberRange(min=1, max=20)])
    notes = TextAreaField('Special Requests')
    submit = SubmitField('Get Free Quote')

@app.route('/', methods=['GET', 'POST'])
def home():
    form = TravelLeadForm()
    
    if form.validate_on_submit():
        lead_data = [
            form.full_name.data,
            form.email.data,
            form.phone.data,
            form.destination.data,
            form.departure_date.data,
            form.travelers_count.data,
            form.notes.data or "N/A"
        ]
        
        # Save to Google Sheet
        save_to_google_sheet(lead_data)
        
        # Send Automated Emails
        send_confirmation_emails(
            form.email.data,
            form.full_name.data,
            form.phone.data,
            form.destination.data,
            form.departure_date.data,
            form.travelers_count.data,
            form.notes.data or "N/A"
        )
        
        return redirect(url_for('home'))
        
    return render_template('index.html', form=form)

if __name__ == '__main__':
    app.run(debug=True)