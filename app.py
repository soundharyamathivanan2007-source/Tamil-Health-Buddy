import streamlit as st
import google.generativeai as genai
from PIL import Image
import edge_tts
import asyncio
import tempfile
import os

st.set_page_config(page_title="Health Report Buddy", page_icon="🏥")
st.title("🏥 Health Report Buddy")
st.write("Upload your medical report and get a simple explanation in your language.")

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

language = st.sidebar.selectbox(
    "Choose your language",
    ["Tamil", "English", "Hindi", "Telugu", "Malayalam"]
)

voices = {
    "Tamil": "ta-IN-PallaviNeural",
    "English": "en-IN-NeerjaNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Telugu": "te-IN-ShrutiNeural",
    "Malayalam": "ml-IN-SobhanaNeural",
}

async def make_voice(text, voice_name):
    communicate = edge_tts.Communicate(text, voice_name)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
        temp_path = f.name
    await communicate.save(temp_path)
    with open(temp_path, "rb") as audio_file:
        audio_bytes = audio_file.read()
    os.remove(temp_path)
    return audio_bytes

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
3. Food plan for this person's health condition
4. Foods and habits to avoid
5. Small health tips

For section 3, do not give general advice. Give a detailed food
plan based only on the abnormal values and health condition in
this report. For every food you suggest, say in one short line
why it helps this condition. Suggest cheap, local, home foods
that are easy to buy. Give the plan like this:
- Early morning: what to drink or eat
- Breakfast: 2 or 3 options, with quantity in simple measures
  like 1 cup, 2 pieces, 1 handful
- Mid-morning snack
- Lunch: rice or millet quantity, vegetables, dal or sambar
- Evening snack
- Dinner: light food options
- How much water to drink in a day
Give vegetarian options first, then separately give egg, fish
or chicken options if they suit this condition.
Also give 5 fruits that are good for this condition and
5 vegetables that are good for this condition.

For section 4, name each food to avoid and say in one short
line why it is bad for this specific condition.

At the end, add one line in {language} saying this is only
general information and a doctor should be consulted.

After that, write exactly this separator on a new line:
---VOICE---
Below the separator, write a voice summary in {language},
in its native script, of about 220 words, so it takes about
2 minutes to speak. Write it like you are speaking to the person.
In the voice summary, tell the main problem in the report,
what is normal, the most important foods to eat in the morning,
afternoon and night, the main foods to avoid, and one health tip.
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
                st.session_state["explanation"] = explanation.strip()
                st.session_state["report_image"] = image

                st.subheader("🔊 Listen to the summary")
                audio_bytes = asyncio.run(
                    make_voice(voice_text.strip(), voices[language])
                )
                st.audio(audio_bytes, format="audio/mp3")

            except Exception as e:
                st.error(f"Something went wrong: {e}")

if "explanation" in st.session_state:
    st.subheader("❓ Ask a question about this report")
    question = st.text_input(
        "Type your question here",
        placeholder="Example: Can I eat mango?"
    )

    if st.button("Ask"):
        if question.strip() == "":
            st.warning("Please type a question first.")
        else:
            with st.spinner("Thinking... please wait"):
                question_prompt = f"""
You are a friendly health assistant. Answer the user's question
using only this medical report. If the answer is not in the
report, say so clearly in {language} and tell them to ask a doctor.

STRICT LANGUAGE RULE:
Write your ENTIRE reply only in {language}, in its native script.
Do not use Tanglish. Only medical names, numbers and units
may stay in English.

Answer in very simple words, in about 80 words.
User question: {question}
"""
                try:
                    answer_response = model.generate_content(
                        [question_prompt, st.session_state["report_image"]]
                    )
                    st.session_state["answer"] = answer_response.text.strip()
                    st.session_state["answer_audio"] = asyncio.run(
                        make_voice(st.session_state["answer"], voices[language])
                    )
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

    if "answer" in st.session_state:
        st.markdown(st.session_state["answer"])
        st.audio(st.session_state["answer_audio"], format="audio/mp3")
