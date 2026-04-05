from flask import Flask, render_template, request, jsonify
from twilio.rest import Client
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# 🔑 Twilio Credentials (loaded from .env)
account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_NUMBER")
user_number = os.getenv("USER_NUMBER")

client = Client(account_sid, auth_token)


# 🔥 SOS FUNCTION
def trigger_sos(lat, lng, source="Unknown"):
    """
    Send SOS SMS with Google Maps link
    """
    print("\n🚨 SOS FUNCTION CALLED")
    print("📍 Location:", lat, lng)
    print("📡 Source:", source)
    print("⏰ Time:", datetime.now())

    # Google Maps link
    location_link = f"https://www.google.com/maps?q={lat},{lng}"

    message = f"""🚨 HELP! I am in danger!
📍 Location ({source}):
{location_link}

⏰ Time: {datetime.now().strftime("%H:%M:%S")}
"""

    try:
        msg = client.messages.create(
            body=message,
            from_=twilio_number,
            to=user_number
        )
        print("✅ SMS sent:", msg.sid)

    except Exception as e:
        print("❌ SMS failed:", e)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/sos', methods=['POST'])
def sos():
    """
    Receives real-time GPS from the device
    """
    print("\n🔥 SOS API HIT")
    data = request.json
    lat = data.get('lat')
    lng = data.get('lng')
    source = data.get('source', 'Unknown')

    # ❌ No hardcoded/fallback coordinates
    if lat is None or lng is None:
        return jsonify({
            "status": "error",
            "message": "GPS coordinates not received. Enable location on your device."
        }), 400

    trigger_sos(lat, lng, source)
    return jsonify({"status": "SOS sent successfully"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)