import streamlit as st
from dotenv import load_dotenv

load_dotenv()  ##load all the nevironment variables
import os
import time
import google.generativeai as genai

from youtube_transcript_api import YouTubeTranscriptApi

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

prompt = """You are a YouTube video summarizer. Summarize the content of the provided transcript in English, Hindi and also, 
give the summary explain in detailed with highlighting the key points and most important information, enhanced and also 
your point of view. Keep the summary under 5000 words: and also if hindi/marathi audio then also transcribe in english """


## ---------------------------------------------------------------- core logic (unchanged behaviour)
def extract_transcript_details(youtube_video_url):
    try:
        video_id = youtube_video_url.split("=")[1]

        transcript_text = YouTubeTranscriptApi.get_transcript(video_id)

        transcript = ""
        for i in transcript_text:
            transcript += " " + i["text"]

        return transcript

    except Exception as e:
        raise e


## getting the summary based on Prompt from Google Gemini Pro
def generate_gemini_content(transcript_text, prompt):
    model = genai.GenerativeModel("gemini-pro")
    response = model.generate_content(prompt + transcript_text)
    return response.text


## ---------------------------------------------------------------- page setup + theme
st.set_page_config(page_title="YSR Transcript", page_icon="✦", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=Sora:wght@300;400;600;800&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, p, label, input, textarea, button {
  font-family: 'Sora', sans-serif !important;
}
h1, h2, h3, .display { font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -0.02em; }

.stApp {
  background: linear-gradient(130deg, #07061a, #120a33, #06202e, #1a0b2e);
  background-size: 400% 400%;
  animation: bgShift 22s ease infinite;
  color: #e9e8ff;
}
@keyframes bgShift { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }

header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.2rem; max-width: 1150px; }

/* floating orbs */
.orb { position: fixed; border-radius: 50%; filter: blur(70px); opacity: .45; z-index: 0; pointer-events: none; }
.orb.a { width: 380px; height: 380px; background:#7c3aed; top:-80px; left:-60px; animation: float 14s ease-in-out infinite; }
.orb.b { width: 320px; height: 320px; background:#06b6d4; bottom:-60px; right:-40px; animation: float 17s ease-in-out infinite reverse; }
.orb.c { width: 220px; height: 220px; background:#ec4899; top:45%; left:55%; opacity:.25; animation: float 20s ease-in-out infinite; }
@keyframes float { 0%,100%{transform:translate(0,0)} 50%{transform:translate(40px,-50px)} }

/* sidebar */
section[data-testid="stSidebar"] {
  background: rgba(255,255,255,.04);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(255,255,255,.1);
}
.brand { font-family:'Space Grotesk'; font-weight:700; font-size:1.5rem;
  background: linear-gradient(90deg,#a78bfa,#22d3ee,#f472b6); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }

/* hero */
.hero { padding: 3.2rem 0 1.5rem; animation: rise .9s ease both; }
.hero .tag { display:inline-block; padding:.35rem .9rem; border-radius:999px; font-size:.8rem;
  background: rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.18); color:#c4b5fd; }
.hero h1 { font-size: clamp(2.4rem, 6vw, 4.6rem); line-height:1.05; margin:1rem 0 .8rem; font-weight:700;
  background: linear-gradient(90deg,#fff,#a78bfa 35%,#22d3ee 70%,#f472b6); background-size:200% auto;
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; animation: shine 6s linear infinite; }
.hero p { color:#b8b6d9; font-size:1.1rem; max-width:640px; }
@keyframes shine { to { background-position: 200% center; } }
@keyframes rise { from{opacity:0; transform:translateY(24px)} to{opacity:1; transform:none} }

/* glass cards */
.glass { background: rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.14); border-radius:22px;
  padding:1.5rem; backdrop-filter: blur(18px); box-shadow: 0 10px 40px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.25);
  transition: transform .35s ease, border-color .35s ease, box-shadow .35s ease; animation: rise .9s ease both; height:100%; }
.glass:hover { transform: translateY(-8px); border-color: rgba(167,139,250,.6); box-shadow: 0 18px 50px rgba(124,58,237,.35), inset 0 1px 0 rgba(255,255,255,.3); }
.glass .ico { font-size:1.8rem; width:54px; height:54px; display:grid; place-items:center; border-radius:16px;
  background: linear-gradient(135deg, rgba(124,58,237,.5), rgba(6,182,212,.4)); margin-bottom:.9rem; }
.glass h3 { margin:.2rem 0 .4rem; font-size:1.2rem; color:#fff; }
.glass p { color:#b8b6d9; font-size:.93rem; margin:0; }
.metric-num { font-family:'Space Grotesk'; font-size:2.6rem; font-weight:700;
  background: linear-gradient(90deg,#a78bfa,#22d3ee); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.metric-lbl { color:#b8b6d9; font-size:.85rem; text-transform:uppercase; letter-spacing:.12em; }

.page-title { font-family:'Space Grotesk'; font-size:2.4rem; font-weight:700; margin-bottom:.2rem; animation: rise .7s ease both; }
.page-sub { color:#b8b6d9; margin-bottom:1.4rem; }

/* transparent reflective buttons */
.stButton > button, .stDownloadButton > button {
  position: relative; overflow: hidden; color:#fff; font-weight:600; letter-spacing:.03em;
  padding:.75rem 1.8rem; border-radius:16px;
  background: linear-gradient(180deg, rgba(255,255,255,.22) 0%, rgba(255,255,255,.06) 50%, rgba(255,255,255,.12) 100%);
  border: 1px solid rgba(255,255,255,.35);
  backdrop-filter: blur(14px);
  box-shadow: 0 8px 30px rgba(124,58,237,.35), inset 0 1px 1px rgba(255,255,255,.6), inset 0 -8px 16px rgba(255,255,255,.04);
  transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
}
.stButton > button::before {
  content:""; position:absolute; top:0; left:-120%; width:60%; height:100%;
  background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
  transform: skewX(-20deg); transition: left .7s ease;
}
.stButton > button:hover { transform: translateY(-3px) scale(1.03); border-color:rgba(255,255,255,.7);
  box-shadow: 0 14px 40px rgba(34,211,238,.4), inset 0 1px 1px rgba(255,255,255,.8); color:#fff; }
.stButton > button:hover::before { left:140%; }
.stButton > button:active { transform: translateY(0) scale(.98); }
.stButton > button:focus { color:#fff; border-color:rgba(255,255,255,.7); }

/* inputs */
.stTextInput input {
  background: rgba(255,255,255,.07) !important; color:#fff !important; border-radius:14px !important;
  border:1px solid rgba(255,255,255,.2) !important; padding:.8rem 1rem !important; backdrop-filter: blur(10px);
}
.stTextInput input:focus { border-color:#22d3ee !important; box-shadow: 0 0 0 3px rgba(34,211,238,.25) !important; }
.stTextInput label p { color:#c4b5fd; }

/* sidebar radio as pills */
div[role="radiogroup"] label { background: rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1);
  padding:.55rem .9rem; border-radius:12px; margin-bottom:.4rem; transition: all .25s ease; width:100%; }
div[role="radiogroup"] label:hover { background: rgba(167,139,250,.2); transform: translateX(4px); }
div[role="radiogroup"] label:has(input:checked) { background: linear-gradient(90deg, rgba(124,58,237,.5), rgba(6,182,212,.35)); border-color: rgba(255,255,255,.4); }
div[role="radiogroup"] label > div:first-child { display:none; }

.result { animation: rise .8s ease both; }
.stImage img { border-radius:20px; box-shadow:0 14px 40px rgba(0,0,0,.5); }
hr { border-color: rgba(255,255,255,.12); }
</style>
<div class="orb a"></div><div class="orb b"></div><div class="orb c"></div>
"""
st.markdown(CSS, unsafe_allow_html=True)

## ---------------------------------------------------------------- state
if "history" not in st.session_state:
    st.session_state.history = []
if "page" not in st.session_state:
    st.session_state.page = "Home"

PAGES = ["Home", "Summarizer", "Dashboard", "About"]


def go(page):
    st.session_state.page = page


with st.sidebar:
    st.markdown('<div class="brand">✦ YSR Transcript</div>', unsafe_allow_html=True)
    st.caption("YouTube to detailed notes")
    st.radio("Navigate", PAGES, key="page", label_visibility="collapsed")
    st.markdown("---")
    st.caption("Represented by Yasir")

page = st.session_state.page


def card(icon, title, text):
    return f'<div class="glass"><div class="ico">{icon}</div><h3>{title}</h3><p>{text}</p></div>'


## ---------------------------------------------------------------- pages
if page == "Home":
    st.markdown(
        """
        <div class="hero">
          <span class="tag">✦ Powered by Google Gemini</span>
          <h1>Turn any YouTube video into detailed notes.</h1>
          <p>Paste a link, and get the full transcript distilled into key points and a summary in English and Hindi, in seconds.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, _ = st.columns([1, 1, 3])
    c1.button("Get Started", on_click=go, args=("Summarizer",), key="cta1")
    c2.button("View Dashboard", on_click=go, args=("Dashboard",), key="cta2")
    st.write("")
    a, b, c = st.columns(3)
    a.markdown(card("🎬", "Paste a link", "Drop in any YouTube URL and see its thumbnail instantly."), unsafe_allow_html=True)
    b.markdown(card("🧠", "AI summaries", "Gemini reads the transcript and highlights what matters most."), unsafe_allow_html=True)
    c.markdown(card("🌐", "Bilingual notes", "Detailed notes in English and Hindi, with Hindi/Marathi audio transcribed."), unsafe_allow_html=True)

elif page == "Summarizer":
    st.markdown('<div class="page-title">YSR Transcript App</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">YouTube Transcript to Detailed Notes Converter</div>', unsafe_allow_html=True)

    youtube_link = st.text_input("Enter YouTube Video Link:", placeholder="https://www.youtube.com/watch?v=...")

    if youtube_link:
        try:
            video_id = youtube_link.split("=")[1]
            print(video_id)
            st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", use_container_width=True)
        except IndexError:
            st.warning("Please enter a full YouTube link like https://www.youtube.com/watch?v=XXXX")

    if st.button("Get Detailed Notes"):
        try:
            with st.spinner("Reading transcript and writing your notes..."):
                start = time.time()
                transcript_text = extract_transcript_details(youtube_link)
                summary = generate_gemini_content(transcript_text, prompt) if transcript_text else None
                elapsed = time.time() - start
            if transcript_text:
                st.session_state.history.append(
                    {"url": youtube_link, "words": len(transcript_text.split()), "secs": round(elapsed, 1)}
                )
                st.markdown('<div class="result">', unsafe_allow_html=True)
                st.markdown("## Detailed Notes By YSR  ")
                st.write(summary)
                st.markdown("</div>", unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Could not generate notes: {e}")

elif page == "Dashboard":
    h = st.session_state.history
    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Your activity in this session</div>', unsafe_allow_html=True)
    total_words = sum(x["words"] for x in h)
    avg = round(sum(x["secs"] for x in h) / len(h), 1) if h else 0
    cols = st.columns(3)
    for col, (num, lbl) in zip(
        cols, [(len(h), "Videos summarized"), (f"{total_words:,}", "Words processed"), (f"{avg}s", "Avg. time")]
    ):
        col.markdown(
            f'<div class="glass"><div class="metric-num">{num}</div><div class="metric-lbl">{lbl}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")
    st.markdown("### Recent videos")
    if not h:
        st.markdown(card("📭", "Nothing yet", "Summarize a video and it will show up here."), unsafe_allow_html=True)
        st.button("Go to Summarizer", on_click=go, args=("Summarizer",), key="dash_cta")
    else:
        for item in reversed(h[-8:]):
            st.markdown(
                f'<div class="glass" style="margin-bottom:.8rem;padding:1rem 1.3rem"><b>{item["url"]}</b>'
                f'<p>{item["words"]:,} words &middot; {item["secs"]}s</p></div>',
                unsafe_allow_html=True,
            )

else:
    st.markdown('<div class="page-title">About</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">What this app does</div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    a.markdown(card("⚙️", "How it works", "Fetches the video's transcript with youtube-transcript-api, then sends it to Google Gemini to write detailed notes."), unsafe_allow_html=True)
    b.markdown(card("👤", "Represented by Yasir", "Built with Streamlit and Python. Requires a GOOGLE_API_KEY to generate summaries."), unsafe_allow_html=True)
