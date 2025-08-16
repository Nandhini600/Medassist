import streamlit as st
from googletrans import Translator
import speech_recognition as sr
from gtts import gTTS
import tempfile

translator = Translator()

st.set_page_config(page_title="MedAssist", layout="centered")  # centered layout for mobile

st.title("🩺 MedAssist – AI Health Assistant")

# --- Columns for input grouping ---
col1, col2 = st.columns(2)

with col1:
    lang = st.selectbox("Language / மொழி", ["English", "தமிழ் (Tamil)"])
    input_method = st.radio("Input method:", ("Text", "Voice"))

with col2:
    age = st.number_input("Age (optional)", min_value=0, max_value=120, value=25)
    chronic = st.text_input("Chronic conditions (optional) / நீண்டநாள் நோய்?")

# --- Voice / Text input ---
symptoms = ""
if input_method == "Text":
    symptoms = st.text_area("Describe your symptoms / உங்கள் அறிகுறிகளை எழுதவும்")
else:
    if st.button("🎤 Record Voice"):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            st.info("Listening... Speak now.")
            audio = r.listen(source)
        try:
            symptoms = r.recognize_google(audio)
            st.success(f"You said: {symptoms}")
        except:
            st.error("Sorry, could not recognize your speech.")
            symptoms = ""

# --- Emergency & Risk lists ---
EMERGENCY_SYMPTOMS_EN = ["chest pain", "shortness of breath", "severe headache", "unconscious", "heavy bleeding", "stroke", "seizure", "poison"]
EMERGENCY_SYMPTOMS_TA = ["மார்பு வலி", "மூச்சுத்திணறல்", "கடுமையான தலைவலி", "மயக்கம்", "அதிக இரத்தப்போக்கு", "ஸ்ட்ரோக்", "fits", "விஷம்"]
CHRONIC_RISK_EN = ["diabetes", "heart", "asthma", "copd", "kidney"]
CHRONIC_RISK_TA = ["சர்க்கரை", "இதயம்", "ஆஸ்தமா", "காபிடி", "சிறுநீரகம்"]

# --- Functions ---
def is_emergency(text, lang):
    text = text.lower()
    keywords = EMERGENCY_SYMPTOMS_TA if lang == "தமிழ் (Tamil)" else EMERGENCY_SYMPTOMS_EN
    return any(word in text for word in keywords)

def is_high_risk(chronic_text, lang):
    if not chronic_text:
        return False
    keywords = CHRONIC_RISK_TA if lang == "தமிழ் (Tamil)" else CHRONIC_RISK_EN
    chronic_text = chronic_text.lower()
    return any(word in chronic_text for word in keywords)

# --- Check Symptoms ---
if st.button("✅ Check Symptoms"):
    if not symptoms.strip():
        st.warning("Please enter or speak your symptoms")
    else:
        emergency = is_emergency(symptoms, lang)
        high_risk = (age >= 65) or is_high_risk(chronic, lang)
        tts_lang = "ta" if lang == "தமிழ் (Tamil)" else "en"

        if emergency:
            st.error("🚨 Emergency detected! Seek immediate care!")
            st.markdown("""
            <a href="tel:108" style="
                display:inline-block;background:#d90429;color:white;
                padding:14px 20px;border-radius:16px;
                text-decoration:none;font-weight:600;font-size:18px;">
                📞 Call Ambulance (108)
            </a>
            """, unsafe_allow_html=True)
            tts_text = "Emergency detected! Call ambulance immediately!" if tts_lang=="en" else "அவசரமாக! உடனே ஆம்புலன்ஸ் அழைக்கவும்!"
        elif high_risk:
            st.warning("⚠️ Moderate risk due to age or chronic condition. Monitor and consult doctor.")
            tts_text = "Moderate risk. Please consult doctor." if tts_lang=="en" else "மதிப்பிடப்பட்ட ஆபத்து. மருத்துவரை அணுகவும்."
        else:
            st.success("Symptoms not urgent. Monitor and rest.")
            tts_text = "Symptoms not urgent. Monitor and rest." if tts_lang=="en" else "அறிகுறிகள் அவசரமற்றவை. கவனிக்கவும் மற்றும் ஓய்வெடுக்கவும்."

        # --- Voice Output ---
        tts = gTTS(tts_text, lang=tts_lang)
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        tts.save(temp_file.name)
        st.audio(temp_file.name, format="audio/mp3")
