import streamlit as st
from PIL import Image
import google.generativeai as genai
import edge_tts
import asyncio

# 1. Page setup
st.set_page_config(page_title="Tamil Health Buddy", page_icon="🩺")
genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

# 2. Language select
language = st.sidebar.selectbox(
    "Choose Language / Mozhi",
    ["Tamil", "English", "Hindi", "Telugu", "Malayalam"]
)

# Language wise voice
voices = {
    "Tamil": "ta-IN-PallaviNeural",
    "English": "en-IN-NeerjaNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Telugu": "te-IN-ShrutiNeural",
    "Malayalam": "ml-IN-SobhanaNeural"
}

# 1.25 speed la voice create panra function
async def make_voice(text, voice):
    communicate = edge_tts.Communicate(text, voice, rate="+25%")
    audio_bytes = b""
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_bytes += chunk["data"]
    return audio_bytes

# 3. Title
if language == "Tamil":
    st.title("🩺 Tamil Health Buddy")
    st.caption("Blood report ah upload pannu, Tamil la puriyura mari sollum")
elif language == "Hindi":
    st.title("🩺 Swasthya Mitra")
    st.caption("Report upload karo, asaan bhasha mein samjho")
else:
    st.title("🩺 Health Buddy")
    st.caption("Upload your blood report, get a simple explanation")

# 4. Report upload
uploaded = st.file_uploader("Upload Report Photo", type=["jpg", "jpeg", "png"])

if uploaded:
    image = Image.open(uploaded)
    st.image(image, caption="Your Report", use_container_width=True)

    if st.button("Explain Report"):
        with st.spinner("Report paakuren... konjam wait pannu"):
            prompt = f"""
            You are a friendly health assistant.
            Read this medical report and explain it in simple {language} language.
            Use easy everyday words.

            Give your answer in these 5 parts only:
            1. Report Summary
            2. Sapdalam / Foods to Eat
            3. Avoid Pannanum / Foods to Avoid or Reduce
            4. One Day Diet Chart - Morning, Afternoon, Evening, Night
            5. Small Health Tips - 3 simple tips

            Last line: "Idhu general information dhan, doctor advice ku badhil illa."
            Translate that line into {language}.
            Do not give medicine names.
            """

            response = model.generate_content([prompt, image])
            explanation = response.text

            st.success("Report Explanation")
            st.write(explanation)

            # 5. Voice ku mattum 1 minute summary
            voice_prompt = f"""
            Indha explanation ah {language} language la romba simple ah summary pannu.
            Maximum 120 words mattum dhan irukanum. Adhuku mela poda koodadhu.
            Main point, sapdalam, avoid pannanum, indha 3 mattum sollu.
            Pesura mari natural ah ezhudhu, heading, number, symbol ellam poda koodadhu.

            Explanation:
            {explanation}
            """
            voice_text = model.generate_content(voice_prompt).text

            st.info("🔊 1 Minute Voice Summary")
            st.write(voice_text)

            try:
                audio = asyncio.run(make_voice(voice_text, voices[language]))
                st.audio(audio, format="audio/mp3")
            except Exception as e:
                st.info("Audio vara mudiyala, text ah padichuko")
