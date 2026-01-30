import streamlit as st
import requests
import csv
import os
import google.generativeai as genai
import time

# =========================================================
# 1. CONFIGURATION (Dhyan se apni Keys yahan dalo)
# =========================================================
YOUTUBE_API_KEY = st.secrets["AIzaSyBrrbeM1v326ondrXB9FxbkI7niYJIeiEI"]
GEMINI_API_KEY = st.secrets["AIzaSyDltbcaXRP2Dvxch_4dgGRf4RdHqGDitCA"]

# Gemini Setup with Error Handling
try:
    genai.configure(api_key=GEMINI_API_KEY)
    ai_model = genai.GenerativeModel('gemini-1.5-flash')
except Exception as e:
    st.error(f"AI Setup Error: {e}")

# =========================================================
# 2. DESIGN & STYLING
# =========================================================
st.set_page_config(page_title="EduHub Pro AI", page_icon="🎓", layout="wide")

st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 20px; background-color: #28a745; color: white; font-weight: bold; }
    .ai-box { background-color: #f0f7ff; padding: 15px; border-radius: 12px; border: 1px solid #cce5ff; color: #004085; }
    .video-card { background: white; padding: 10px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
    </style>
    """, unsafe_allow_html=True)

# =========================================================
# 3. FUNCTIONS (With Network Bypass)
# =========================================================
def get_videos(query):
    try:
        url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&q={query}+educational+lecture&key={YOUTUBE_API_KEY}&maxResults=6&type=video"
        r = requests.get(url)
        return r.json().get('items', [])
    except:
        return []

def get_ai_advice(topic):
    # Local connection issues ko handle karne ke liye retry logic
    for attempt in range(2):
        try:
            prompt = f"Give 3 very short study tips for {topic} in Hinglish."
            response = ai_model.generate_content(prompt)
            if response and response.text:
                return response.text
        except Exception as e:
            time.sleep(1)
            continue
    return "💡 Tip: NCERT concepts ko dhyan se padhein aur pyq solve karein. (AI local network par connect nahi ho pa raha, Live hone par chal jayega!)"

def save_user(name, email, goal):
    file = 'students_data.csv'
    exists = os.path.isfile(file)
    with open(file, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not exists: writer.writerow(['Name', 'Email', 'Goal'])
        writer.writerow([name, email, goal])

# =========================================================
# 4. MAIN INTERFACE
# =========================================================
st.title("🎓 EduHub Pro AI")
st.write("---")

col_main, col_side = st.columns([3, 1])

with col_side:
    st.subheader("👤 Profile")
    with st.container(border=True):
        n = st.text_input("Naam")
        e = st.text_input("Email")
        g = st.selectbox("Goal", ["SSC", "UPSC", "JEE", "NEET", "Other"])
        if st.button("Save & Register"):
            if n and e:
                save_user(n, e, g)
                st.success("Done! ✅")

with col_main:
    q = st.text_input("🔍 Search Topic...", placeholder="e.g. Physical Education")
    
    if q:
        # AI Section
        st.markdown("### 🤖 AI Study Strategy")
        advice = get_ai_advice(q)
        st.markdown(f'<div class="ai-box">{advice}</div>', unsafe_allow_html=True)
        
        st.write("---")
        
        # Videos Section
        videos = get_videos(q)
        if videos:
            cols = st.columns(3)
            for i, v in enumerate(videos):
                with cols[i % 3]:
                    st.image(v['snippet']['thumbnails']['high']['url'])
                    st.caption(v['snippet']['title'][:60])

                    st.link_button("Watch", f"https://youtube.com/watch?v={v['id']['videoId']}")
