from flask import Flask, request # Flask web framework import
import requests # Used to make HTTP requests (e.g., to WhatsApp API)
import openai # OpenAI Python client library for AI responses
import threading # For running auto-resume_chatbot in a separate thread
import time # For time-related functions like sleep
import os # Environment variables ke liye, production mein behtar practice hai

# --- Flask application ko initialize karein ---
app = Flask(__name__)

# --- Apne credentials yahan daalein ---
# !!! ZAROORI SECURITY WARNING !!!
# Production environment mein, in credentials ko environment variables se load karna chahiye
# maslan: os.environ.get("VERIFY_TOKEN")
# Isse aapke credentials code mein expose hone se bach jate hain.
# Filhaal, aapke diye gaye values yahan hain.
VERIFY_TOKEN = "EAAOUQXWuAYEBOxZAZAFNZBE8ZCBzDLa1ON5yZC7fZAvRhZCAaKDaOYmjaKAdjmjywo0I6ZBsjJABGKIIRUaAPL5Kpu8xQDzB1gInHlceGQQZACuMIBrFfYnwLtWBNqemxodyH6KnaUkZCtPM6zIZA33cgeTZCvzShkpvA7ROfbyuMZB7CnSTA5x6Fy8f4nWfizydZCCNXrFlfWG6ACKgMtS1nM1ZBSOuCnQ4x5lwE00FhoZD" # Meta for Developers se hasil karein
WHATSAPP_TOKEN = "EAAOUQXWuAYEBOxZAZAFNZBE8ZCBzDLa1ON5yZC7fZAvRhZCAaKDaOYmjaKAdjmjywo0I6ZBsjJABGKIIRUaAPL5Kpu8xQDzB1gInHlceGQQZACuMIBrFfYnwLtWBNqemxodyH6KnaUkZCtPM6zIZA33cgeTZCvzShkpvA7ROfbyuMZB7CnSTA5x6Fy8f4nWfizydZCCNXrFlfWG6ACKgMtS1nM1ZBSOuCnQ4x5lwE00FhoZDD" # Meta App Dashboard se permanent access token
PHONE_NUMBER_ID = "672651139266663" # Meta App Dashboard se phone number ID
openai.api_key = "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" # Apni OpenAI API key yahan daalein

# --- Chatbot mode ko manage karne ke liye global state ---
# "bot" mode mein chatbot automatic jawab dega.
# "human" mode mein chatbot pause ho jayega aur human agent ko allow karega.
# Note: Multiple users ke liye, har user ke liye alag state database mein store karna behtar hai.
state = {"mode": "bot", "last_human_interaction_time": None}

# --- Utility functions ---

def auto_resume_chatbot():
    """
    10 minute ki inactivity ke baad chatbot ko automatically 'bot' mode mein
    dobara activate karta hai agar woh 'human' mode mein ho.
    Yeh function ek alag thread mein run hota hai taaki main application block na ho.
    """
    time.sleep(600)  # 10 minutes (600 seconds) wait karein
    if state["mode"] == "human":
        state["mode"] = "bot"
        print("🤖 Chatbot reactivated after admin inactivity.")

def set_human_mode():
    """
    Chatbot mode ko 'human' par set karta hai aur auto-resume timer start karta hai.
    """
    state["mode"] = "human"
    state["last_human_interaction_time"] = time.time()
    # Auto-resume ko alag thread mein shuru karein
    threading.Thread(target=auto_resume_chatbot).start()
    print("👨‍💼 Chatbot switched to human assistance mode.")

def main_menu():
    """
    Oelixir chatbot ke liye main menu text return karta hai, WhatsApp formatting ke sath.
    """
    return (
        "\U0001F33F *Oelixir – Crafted by Nature*\n"
        "Please type an option number:\n\n"
        "1. About Oelixir\n"
        "2. Castor Oil\n"
        "3. Coconut Oil\n"
        "4. Sesame Oil\n"
        "5. Oil Combos\n"
        "6. Shop Now 🛒\n"
        "8. Quick Buy\n"
        "9. Main Menu 🔁\n"
        "0. Live Assistance 👨‍💼"
    )
    # Agar aap Urdu menu chahte hain to neeche wala uncomment karein aur upar wala comment kar dein:
    # return (
    #     "\U0001F33F *اوایلیکسر – قدرت کے ذریعے تیار کردہ*\n"
    #     "براہ کرم ایک آپشن نمبر ٹائپ کریں:\n\n"
    #     "1. اوایلیکسر کے بارے میں\n"
    #     "2. ارنڈی کا تیل\n"
    #     "3. ناریل کا تیل\n"
    #     "4. تل کا تیل\n"
    #     "5. تیل کے کمبوز\n"
    #     "6. ابھی خریدیں 🛒\n"
    #     "8. فوری آرڈر\n"
    #     "9. مرکزی مینو 🔁\n"
    #     "0. براہ راست معاونت 👨‍💼"
    # )

def get_ai_reply(user_message):
    """
    OpenAI ke GPT-3.5-turbo model ka istemal karke user ke message ka jawab generate karta hai.
    OpenAI API calls ke liye basic error handling shamil hai.
    """
    try:
        res = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an assistant for Oelixir Organic Oils. Provide concise and helpful answers. Keep responses focused on Oelixir products and services."},
                {"role": "user", "content": user_message}
            ]
        )
        return res.choices[0].message.content.strip()
    except openai.AuthenticationError:
        print("OpenAI Error: Invalid API key or authentication issue. Please check your OpenAI API key.")
        return "🤖 Sorry, I couldn't connect to the AI. Please check the OpenAI API key."
    except openai.RateLimitError:
        print("OpenAI Error: Rate limit exceeded. Too many requests.")
        return "🤖 I'm getting too many requests. Please try again in a moment."
    except Exception as e:
        print(f"OpenAI Error during AI reply generation: {e}")
        return "🤖 Sorry, I'm currently unavailable to generate an AI response. Try again later."

def send_whatsapp_message(to_number, message_body):
    """
    WhatsApp Business API ka istemal karke specified WhatsApp number par text message bhejta hai.
    Network aur API issues ke liye error handling shamil hai.
    """
    # CORRECTED URL FORMAT: Pura URL f-string ke andar hai
    url = f"[https://graph.facebook.com/v18.0/](https://graph.facebook.com/v18.0/){PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": message_body}
    }
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()  # Bad responses (4xx ya 5xx) ke liye HTTPError uthata hai
        print(f"Sent message to {to_number}: {response.json()}")
    except requests.exceptions.HTTPError as e:
        print(f"Error sending message (HTTP Status {e.response.status_code}): {e.response.text}")
    except requests.exceptions.RequestException as e: # Catches all other requests-related errors
        print(f"Error sending message (Network/Connection Error): {e}")

# --- Flask Routes ---

@app.route("/", methods=["GET"])
def index():
    """
    Flask app chal raha hai iski tasdeeq ke liye ek simple root route.
    """
    return "💡 Oelixir WhatsApp Bot chal raha hai aur webhooks ka intezar kar raha hai!"

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    """
    Meta ke webhook system se GET requests (webhook verification ke liye) aur
    POST requests (incoming WhatsApp messages ke liye) dono ko handle karta hai.
    """
    if request.method == "GET":
        # Meta ka webhook verification challenge
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode and token:
            if mode == "subscribe" and token == VERIFY_TOKEN:
                print("Webhook Verified! Challenge wapas bhej rahe hain.")
                return challenge, 200
            else:
                print("Webhook Verification Failed: Invalid token.")
                return "Invalid verification token", 403
        print("Webhook Verification Failed: Missing parameters.")
        return "Missing parameters for verification", 400

    elif request.method == "POST":
        # Incoming message ya event from WhatsApp
        data = request.get_json()
        # print(f"Received Webhook Data: {data}") # Zyada debugging ke liye uncomment karein

        try:
            # Check karein ke webhook payload mein 'entry' aur 'messages' shamil hain
            if "entry" in data and data["entry"] and \
               "changes" in data["entry"][0] and data["entry"][0]["changes"] and \
               "value" in data["entry"][0]["changes"][0] and \
               "messages" in data["entry"][0]["changes"][0]["value"] and \
               data["entry"][0]["changes"][0]["value"]["messages"]:

                message = data["entry"][0]["changes"][0]["value"]["messages"][0]
                user_id = message["from"]  # Bhejne wale ka WhatsApp number

                # --- Confirm karein ke yeh text message hai ---
                if message["type"] == "text":
                    user_msg = message["text"]["body"]  # Asli text content
                    print(f"Received message from {user_id}: {user_msg}")

                    # --- Chatbot Logic ---
                    if state["mode"] == "human":
                        # Agar human mode mein hai, to simply log karein ya forward karein, auto-reply na karein
                        print(f"Chatbot paused hai, message human agent ko bhej diya gaya: '{user_msg}' from {user_id}")
                        # Yahan aap message ko kisi CRM ya support system par forward karne ka code add kar sakte hain.
                        return "Chatbot paused hai", 200

                    reply_text = ""
                    # Specific menu options ko handle karein
                    if user_msg.lower() in ["hi", "hello", "menu", "9"]:
                        reply_text = main_menu()
                    elif user_msg == "1":
                        reply_text = "🌿 *About Oelixir*\nPremium skincare oils with ancient beauty secrets.\n✅ Cold-Pressed\n✅ No chemicals\n✅ Pure & Trusted."
                    elif user_msg == "2":
                        reply_text = "🛢 *Castor Oil – Rs. 1499*\n- Hydrates & boosts collagen\n- Reduces wrinkles\n- Promotes hair growth"
                    elif user_msg == "3":
                        reply_text = "🥥 *Coconut Oil – Rs. 2199*\n- Soothes & heals\n- Antibacterial\n- Hair shine booster"
                    elif user_msg == "4":
                        reply_text = "🌻 *Sesame Oil – Rs. 1499*\n- Protects skin\n- Natural SPF\n- Strengthens roots"
                    elif user_msg == "5":
                        reply_text = "📦 *Combos*\nBox 1 – Sesame+Castor – Rs.1999\nBox 2 – Castor+Coconut – Rs.2199\nBox 3 – Sesame+Coconut – Rs.2199\nBox 4 – All 3 – Rs.2999"
                    elif user_msg == "6":
                        reply_text = "🛍 *Shop Now*\nType 1–7 for product, then provide:\n- Name\n- Phone\n- Address\n- Payment Method"
                    elif user_msg == "8":
                        reply_text = "🛒 *Quick Order*\nSend:\nProduct No (1–7)\nName\nPhone\nAddress\nPayment Method"
                    elif user_msg == "0":
                        reply_text = "👨‍� *Live Assistant Activated*\nPlease wait, our agent will join shortly."
                        set_human_mode() # Live assistance request hone par human mode par switch karein
                    else:
                        # Agar koi direct menu option match nahi karta, to OpenAI se jawab hasil karein
                        reply_text = get_ai_reply(user_msg)

                    # Generate kiya gaya jawab user ko wapas bhejein
                    if reply_text:  # Sirf tab bhejein jab koi reply ho
                        send_whatsapp_message(user_id, reply_text)
                else:
                    print(f"Non-text message type received: {message['type']}. Processing nahi kar rahe.")

            else:
                # Yeh block un webhooks ko pakarta hai jo text messages nahi hain (maslan, status updates, read receipts)
                print("Received non-message webhook event or unexpected payload structure.")

        except KeyError as e:
            print(f"Webhook Error: Missing expected key in payload: {e}. Full data: {data}")
            # Aksar yeh hota hai agar incoming webhook status update ya reaction ho, text message nahi.
        except Exception as e:
            # Webhook processing ke dauran kisi bhi digar aam ghalti ko pakarein
            print(f"General Webhook Processing Error: {e}")

        return "Received", 200  # Meta ko acknowledgement ke liye hamesha 200 return karein

# --- Flask App ko run karein ---
if __name__ == '__main__':
    # Jab local chal raha ho, debug=True set karein auto-reloading aur behtar error messages ke liye.
    # ZAROORI: Production environment mein hamesha debug=False set karein security aur performance ke liye.
    app.run(debug=True, port=5000) # Aap port change kar sakte hain agar 5000 use mein ho