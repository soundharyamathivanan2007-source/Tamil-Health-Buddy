import streamlit as st
import google.generativeai as genai
from PIL import Image
import edge_tts
import asyncio
import tempfile
import os

st.set_page_config(page_title="Health Report Buddy", page_icon="🏥")

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

language = st.sidebar.selectbox(
    "Choose your language / உங்கள் மொழியைத் தேர்ந்தெடுக்கவும்",
    ["Tamil", "English", "Hindi", "Telugu", "Malayalam"]
)

texts = {
    "Tamil": {
        "title": "🏥 உடல்நல அறிக்கை நண்பன்",
        "subtitle": "உங்கள் மருத்துவ அறிக்கையை பதிவேற்றுங்கள், உங்கள் மொழியில் எளிய விளக்கம் கிடைக்கும்.",
        "compare_option": "📊 பழைய அறிக்கையுடன் ஒப்பிடவா?",
        "upload": "உங்கள் புதிய அறிக்கை படத்தை பதிவேற்றுங்கள்",
        "old_upload": "உங்கள் பழைய அறிக்கை படத்தை பதிவேற்றுங்கள்",
        "caption": "நீங்கள் பதிவேற்றிய புதிய அறிக்கை",
        "old_caption": "நீங்கள் பதிவேற்றிய பழைய அறிக்கை",
        "explain": "அறிக்கையை விளக்கு",
        "reading": "உங்கள் அறிக்கையைப் படிக்கிறேன்... கொஞ்சம் காத்திருங்கள்",
        "listen": "🔊 சுருக்கத்தைக் கேளுங்கள்",
        "ask_title": "❓ இந்த அறிக்கை பற்றி கேள்வி கேளுங்கள்",
        "ask_label": "✍️ உங்கள் கேள்வியை இங்கே எழுதுங்கள்",
        "ask_example": "உதாரணம்: நான் மாம்பழம் சாப்பிடலாமா?",
        "ask_button": "கேள்",
        "voice_label": "🎤 அல்லது பேசி கேளுங்கள்",
        "voice_button": "பேசிய கேள்வியைக் கேள்",
        "thinking": "யோசிக்கிறேன்... கொஞ்சம் காத்திருங்கள்",
        "empty": "முதலில் ஒரு கேள்வி எழுதுங்கள்.",
        "error": "ஏதோ தவறு நடந்தது",
    },
    "English": {
        "title": "🏥 Health Report Buddy",
        "subtitle": "Upload your medical report and get a simple explanation in your language.",
        "compare_option": "📊 Compare with old report?",
        "upload": "Upload your new report image",
        "old_upload": "Upload your old report image",
        "caption": "Your uploaded new report",
        "old_caption": "Your uploaded old report",
        "explain": "Explain Report",
        "reading": "Reading your report... please wait",
        "listen": "🔊 Listen to the summary",
        "ask_title": "❓ Ask a question about this report",
        "ask_label": "✍️ Type your question here",
        "ask_example": "Example: Can I eat mango?",
        "ask_button": "Ask",
        "voice_label": "🎤 Or ask by speaking",
        "voice_button": "Ask by voice",
        "thinking": "Thinking... please wait",
        "empty": "Please type a question first.",
        "error": "Something went wrong",
    },
    "Hindi": {
        "title": "🏥 स्वास्थ्य रिपोर्ट दोस्त",
        "subtitle": "अपनी मेडिकल रिपोर्ट अपलोड करें और अपनी भाषा में आसान समझ पाएं।",
        "compare_option": "📊 पुरानी रिपोर्ट से तुलना करें?",
        "upload": "अपनी नई रिपोर्ट की तस्वीर अपलोड करें",
        "old_upload": "अपनी पुरानी रिपोर्ट की तस्वीर अपलोड करें",
        "caption": "आपकी अपलोड की गई नई रिपोर्ट",
        "old_caption": "आपकी अपलोड की गई पुरानी रिपोर्ट",
        "explain": "रिपोर्ट समझाओ",
        "reading": "आपकी रिपोर्ट पढ़ रहा हूँ... कृपया प्रतीक्षा करें",
        "listen": "🔊 सारांश सुनें",
        "ask_title": "❓ इस रिपोर्ट के बारे में सवाल पूछें",
        "ask_label": "✍️ अपना सवाल यहाँ लिखें",
        "ask_example": "उदाहरण: क्या मैं आम खा सकता हूँ?",
        "ask_button": "पूछो",
        "voice_label": "🎤 या बोलकर पूछें",
        "voice_button": "बोलकर पूछो",
        "thinking": "सोच रहा हूँ... कृपया प्रतीक्षा करें",
        "empty": "पहले एक सवाल लिखें।",
        "error": "कुछ गलत हो गया",
    },
    "Telugu": {
        "title": "🏥 ఆరోగ్య నివేదిక స్నేహితుడు",
        "subtitle": "మీ వైద్య నివేదికను అప్‌లోడ్ చేయండి, మీ భాషలో సులభమైన వివరణ పొందండి.",
        "compare_option": "📊 పాత నివేదికతో పోల్చాలా?",
        "upload": "మీ కొత్త నివేదిక చిత్రాన్ని అప్‌లోడ్ చేయండి",
        "old_upload": "మీ పాత నివేదిక చిత్రాన్ని అప్‌లోడ్ చేయండి",
        "caption": "మీరు అప్‌లోడ్ చేసిన కొత్త నివేదిక",
        "old_caption": "మీరు అప్‌లోడ్ చేసిన పాత నివేదిక",
        "explain": "నివేదికను వివరించు",
        "reading": "మీ నివేదికను చదువుతున్నాను... దయచేసి వేచి ఉండండి",
        "listen": "🔊 సారాంశం వినండి",
        "ask_title": "❓ ఈ నివేదిక గురించి ప్రశ్న అడగండి",
        "ask_label": "✍️ మీ ప్రశ్నను ఇక్కడ రాయండి",
        "ask_example": "ఉదాహరణ: నేను మామిడి పండు తినవచ్చా?",
        "ask_button": "అడుగు",
        "voice_label": "🎤 లేదా మాట్లాడి అడగండి",
        "voice_button": "మాట్లాడి అడుగు",
        "thinking": "ఆలోచిస్తున్నాను... దయచేసి వేచి ఉండండి",
        "empty": "ముందుగా ఒక ప్రశ్న రాయండి.",
        "error": "ఏదో తప్పు జరిగింది",
    },
    "Malayalam": {
        "title": "🏥 ആരോഗ്യ റിപ്പോർട്ട് സുഹൃത്ത്",
        "subtitle": "നിങ്ങളുടെ മെഡിക്കൽ റിപ്പോർട്ട് അപ്‌ലോഡ് ചെയ്യൂ, നിങ്ങളുടെ ഭാഷയിൽ ലളിതമായ വിശദീകരണം നേടൂ.",
        "compare_option": "📊 പഴയ റിപ്പോർട്ടുമായി താരതമ്യം ചെയ്യണോ?",
        "upload": "നിങ്ങളുടെ പുതിയ റിപ്പോർട്ട് ചിത്രം അപ്‌ലോഡ് ചെയ്യൂ",
        "old_upload": "നിങ്ങളുടെ പഴയ റിപ്പോർട്ട് ചിത്രം അപ്‌ലോഡ് ചെയ്യൂ",
        "caption": "നിങ്ങൾ അപ്‌ലോഡ് ചെയ്ത പുതിയ റിപ്പോർട്ട്",
        "old_caption": "നിങ്ങൾ അപ്‌ലോഡ് ചെയ്ത പഴയ റിപ്പോർട്ട്",
        "explain": "റിപ്പോർട്ട് വിശദീകരിക്കൂ",
        "reading": "നിങ്ങളുടെ റിപ്പോർട്ട് വായിക്കുന്നു... ദയവായി കാത്തിരിക്കൂ",
        "listen": "🔊 സംഗ്രഹം കേൾക്കൂ",
        "ask_title": "❓ ഈ റിപ്പോർട്ടിനെക്കുറിച്ച് ചോദ്യം ചോദിക്കൂ",
        "ask_label": "✍️ നിങ്ങളുടെ ചോദ്യം ഇവിടെ എഴുതൂ",
        "ask_example": "ഉദാഹരണം: എനിക്ക് മാങ്ങ കഴിക്കാമോ?",
        "ask_button": "ചോദിക്കൂ",
        "voice_label": "🎤 അല്ലെങ്കിൽ സംസാരിച്ച് ചോദിക്കൂ",
        "voice_button": "സംസാരിച്ച് ചോദിക്കൂ",
        "thinking": "ആലോചിക്കുന്നു... ദయവായി കാത്തിരിക്കൂ",
        "empty": "ആദ്യം ഒരു ചോദ്യം എഴുതൂ.",
        "error": "എന്തോ തെറ്റ് സംഭവിച്ചു",
    },
}

t = texts[language]

compare = st.sidebar.checkbox(t["compare_option"])

st.title(t["title"])
st.write(t["subtitle"])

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
    t["upload"],
    type=["jpg", "jpeg", "png"],
    key="new_report"
)

old_file = None
if compare:
    old_file = st.file_uploader(
        t["old_upload"],
        type=["jpg", "jpeg", "png"],
        key="old_report"
    )

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption=t["caption"], use_container_width=True)

    old_image = None
    if old_file is not None:
        old_image = Image.open(old_file)
        st.image(old_image, caption=t["old_caption"], use_container_width=True)

    if st.button(t["explain"]):
        with st.spinner(t["reading"]):
            if old_image is not None:
                compare_part = f"""
IMPORTANT: Two report images are given.
The FIRST image is the NEW report. The SECOND image is the OLD report.
Explain mainly the NEW report.
Add one extra section after section 5, with the heading
translated into {language}, meaning:
6. Compared with your old report

STRICT TABLE RULE FOR SECTION 6:
You MUST give the comparison ONLY as a markdown table.
Do NOT use bullet points in section 6.
The table must have exactly 4 columns.
Write the table in markdown format, with a separator line
of dashes as the second line.
Compare every value that is present in both reports, one
test in each row of the table.

STRICT TABLE LANGUAGE RULE:
The reply language is {language}.
Column headings MUST be written in {language} native script,
meaning: Test name, Old value, New value, Result.
The last column MUST be written in {language} native script.
Never write the English words Better, Worse or Same in the
table unless the reply language is English.
For Tamil, write நல்லது for better, கவனம் for worse,
and அப்படியே for same.
For Telugu, Hindi and Malayalam, use the same meanings in
that language's native script.
Add an emoji after that word: ✅ for better, ⚠️ for worse,
➖ for same.
Only the test names like Hemoglobin and the numbers may
stay in English.
After the table, say in 2 or 3 lines in {language} if the
person's health is improving or needs more care.
In the voice summary, also tell the most important change
compared with the old report.
"""
            else:
                compare_part = ""

            prompt = f"""
You are a friendly health assistant. Explain this medical report
in very simple words, like you are talking to a family member
who does not know medical terms.
{compare_part}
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
                if old_image is not None:
                    response = model.generate_content([prompt, image, old_image])
                else:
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

                st.subheader(t["listen"])
                audio_bytes = asyncio.run(
                    make_voice(voice_text.strip(), voices[language])
                )
                st.audio(audio_bytes, format="audio/mp3")

            except Exception as e:
                st.error(f"{t['error']}: {e}")

if "explanation" in st.session_state:
    st.subheader(t["ask_title"])

    question = st.text_input(
        t["ask_label"],
        placeholder=t["ask_example"]
    )

    if st.button(t["ask_button"]):
        if question.strip() == "":
            st.warning(t["empty"])
        else:
            with st.spinner(t["thinking"]):
                question_prompt = f"""
You are a friendly health assistant. First look at this medical
report and understand the person's health condition and abnormal
values. Then answer the user's question for THIS person.

If the question is about a value in the report, answer from
the report. If the question is about food, drink, exercise or
daily habits, like can I drink milk or can I eat mango, do not
say the information is not in the report. Answer yes, no, or
only a little, based on this person's condition in the report.
Say how much is okay, when to take it, and why, in simple words.
Only tell them to ask a doctor if the question is about changing
medicine, stopping medicine, or a serious symptom.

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
                    st.error(f"{t['error']}: {e}")

    voice_question = st.audio_input(t["voice_label"])

    if voice_question is not None:
        if st.button(t["voice_button"]):
            with st.spinner(t["thinking"]):
                voice_prompt = f"""
You are a friendly health assistant. The user has asked a
question by voice. First understand the spoken question.
Then look at this medical report and understand the person's
health condition and abnormal values. Answer for THIS person.

If the question is about a value in the report, answer from
the report. If the question is about food, drink, exercise or
daily habits, like can I drink milk or can I eat mango, do not
say the information is not in the report. Answer yes, no, or
only a little, based on this person's condition in the report.
Say how much is okay, when to take it, and why, in simple words.
Only tell them to ask a doctor if the question is about changing
medicine, stopping medicine, or a serious symptom.

STRICT LANGUAGE RULE:
Write your ENTIRE reply only in {language}, in its native script.
Do not use Tanglish. Only medical names, numbers and units
may stay in English.

Answer in very simple words, in about 80 words.
"""
                try:
                    audio_part = {
                        "mime_type": "audio/wav",
                        "data": voice_question.getvalue(),
                    }
                    answer_response = model.generate_content(
                        [voice_prompt, st.session_state["report_image"], audio_part]
                    )
                    st.session_state["answer"] = answer_response.text.strip()
                    st.session_state["answer_audio"] = asyncio.run(
                        make_voice(st.session_state["answer"], voices[language])
                    )
                except Exception as e:
                    st.error(f"{t['error']}: {e}")

    if "answer" in st.session_state:
        st.markdown(st.session_state["answer"])
        st.audio(st.session_state["answer_audio"], format="audio/mp3")
