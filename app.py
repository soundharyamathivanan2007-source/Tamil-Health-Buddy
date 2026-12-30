import streamlit as st
import google.generativeai as genai
from PIL import Image
from gtts import gTTS
import io

st.set_page_config(page_title="Health Report Buddy", page_icon="🏥")
st.title("🏥 Health Report Buddy")
st.write("Upload your medical report and get a simple explanation in your language.")

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

language = st.sidebar.selectbox(
    "Choose your language",
    ["Tamil", "English", "Hindi", "Telugu", "Malayalam"]
)

voice_codes = {
    "Tamil": "ta",
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Malayalam": "ml",
}

uploaded_file = st.file_uploader(
    "Upload your report image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Your uploaded report", use_container_width=True)

    if st.button("Explain Report"):
        with st.spinner("Reading your report... please wait"):
            prompt = f"""
You are a friendly health assistant. Explain this medical report
in very simple words, like you are talking to a family member
who does not know medical terms.

STRICT LANGUAGE RULE:
Write your ENTIRE reply only in {language}.
Use only the native script of {language}.
For example, Tamil must be written in Tamil script, and
Telugu must be written in Telugu script.
Do not use Tanglish. Do not mix English sentences.
Only medical names, test names, numbers and units may stay
in English. All headings must also be in {language}.

Write these 5 sections, with the headings translated into {language}:
1. What this report says
2. What is normal and what needs attention
3. Foods to eat
4. Foods and habits to avoid
5. Small health tips

At the end, add one line in {language} saying this is only
general information and a doctor should be consulted.

After that, write exactly this separator on a new line:
---VOICE---
Below the separator, write a short voice summary in {language},
in its native script, of about 130 words, so it takes about
1 minute to speak. Write it like you are speaking to the person.
Do not repeat the headings in the voice summary.
"""
            try:
                response = model.generate_content([prompt, image])
                full_text = response.text

                if "---VOICE---" in full_text:
                    explanation, voice_text = full_text.split("---VOICE---", 1)
                else:
                    explanation = full_text
                    voice_text = full_text

                st.markdown(explanation.strip())

                st.subheader("🔊 Listen to the summary")
                tts = gTTS(text=voice_text.strip(), lang=voice_codes[language])
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)
                st.audio(audio_buffer.getvalue(), format="audio/mp3")

            except Exception as e:
                st.error(f"Something went wrong: {e}")
