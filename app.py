import streamlit as st
from gtts import gTTS
import datetime
import os
import io
import sqlite3
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from pydub import AudioSegment

st.set_page_config(page_title="SP Soul Studio AI", page_icon="🎵", layout="wide")

# ------------------ API KEY ------------------ #
import os
from groq import Groq

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY)

# ------------------ DATABASE ------------------ #
def init_db():
    conn = sqlite3.connect("songs.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mood TEXT, style TEXT, language TEXT,
        tempo TEXT, theme TEXT, lyrics TEXT,
        created_at TEXT
    )''')
    conn.commit()
    conn.close()

def save_song(mood, style, language, tempo, theme, lyrics):
    conn = sqlite3.connect("songs.db")
    c = conn.cursor()
    c.execute("INSERT INTO songs (mood, style, language, tempo, theme, lyrics, created_at) VALUES (?,?,?,?,?,?,?)",
              (mood, style, language, tempo, theme, lyrics, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_all_songs():
    conn = sqlite3.connect("songs.db")
    c = conn.cursor()
    c.execute("SELECT * FROM songs ORDER BY id DESC")
    songs = c.fetchall()
    conn.close()
    return songs

def delete_song(song_id):
    conn = sqlite3.connect("songs.db")
    c = conn.cursor()
    c.execute("DELETE FROM songs WHERE id=?", (song_id,))
    conn.commit()
    conn.close()

init_db()

# ------------------ SESSION STATE ------------------ #
if "history" not in st.session_state:
    st.session_state.history = []
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hey! 👋 I'm your SP Soul Studio AI assistant. Ask me anything about songwriting, music, lyrics feedback, or just chat! 🎵"}
    ]

# ------------------ CUSTOM UI ------------------ #
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Poppins:wght@300;400;600&display=swap');

* { font-family: 'Poppins', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0a0a1a, #1a0a2e, #0a1628);
    color: white;
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    color: #ff4b4b !important;
    text-shadow: 0 0 20px rgba(255,75,75,0.5);
}

.stButton>button {
    background: linear-gradient(90deg, #ff4b4b, #f857a6) !important;
    color: white !important;
    border-radius: 12px !important;
    height: 3.5em !important;
    width: 100% !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    border: none !important;
    box-shadow: 0 4px 15px rgba(255,75,75,0.4) !important;
}

.stButton>button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(255,75,75,0.6) !important;
}

.stDownloadButton>button {
    background: linear-gradient(90deg, #11998e, #38ef7d) !important;
    color: white !important;
    border-radius: 12px !important;
    width: 100% !important;
    font-weight: 600 !important;
}

.song-card {
    background: linear-gradient(135deg, rgba(255,75,75,0.1), rgba(248,87,166,0.1));
    border: 1px solid rgba(255,75,75,0.3);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 15px;
}

.stat-card {
    background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    margin-bottom: 15px;
}

.stat-number {
    font-family: 'Orbitron', sans-serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #f857a6;
    text-shadow: 0 0 15px rgba(248,87,166,0.5);
}

.badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    margin: 2px;
}

.badge-mood  { background: rgba(255,75,75,0.2);   border: 1px solid #ff4b4b; color: #ff4b4b; }
.badge-style { background: rgba(248,87,166,0.2);  border: 1px solid #f857a6; color: #f857a6; }
.badge-tempo { background: rgba(56,239,125,0.2);  border: 1px solid #38ef7d; color: #38ef7d; }

/* Chat bubbles */
.chat-user {
    background: linear-gradient(90deg, #ff4b4b, #f857a6);
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 18px;
    margin: 8px 0;
    margin-left: 20%;
    font-size: 15px;
}

.chat-bot {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.1);
    color: white;
    border-radius: 18px 18px 18px 4px;
    padding: 12px 18px;
    margin: 8px 0;
    margin-right: 20%;
    font-size: 15px;
}

.chat-container {
    max-height: 450px;
    overflow-y: auto;
    padding: 10px;
    border: 1px solid rgba(255,75,75,0.2);
    border-radius: 16px;
    background: rgba(0,0,0,0.2);
    margin-bottom: 15px;
}

.glow-text {
    text-shadow: 0 0 10px rgba(255,75,75,0.8), 0 0 20px rgba(255,75,75,0.4);
}
</style>
""", unsafe_allow_html=True)

# ------------------ HEADER ------------------ #
st.markdown("""
<div style='text-align:center; padding: 20px 0;'>
    <h1 class='glow-text'>🎵 SP Soul Studio AI</h1>
    <p style='color:#aaa; font-size:18px; margin-top:-10px;'>
        AI Lyrics • Voice Synthesis • Waveform • Chat Assistant
    </p>
</div>
""", unsafe_allow_html=True)
st.markdown("---")

# ------------------ WAVEFORM ------------------ #
def generate_waveform(audio_bytes):
    try:
        audio = AudioSegment.from_mp3(io.BytesIO(audio_bytes))
        samples = np.array(audio.get_array_of_samples())
        downsample = max(1, len(samples) // 1000)
        samples = samples[::downsample]
        samples = samples / np.max(np.abs(samples))

        fig, ax = plt.subplots(figsize=(12, 3))
        fig.patch.set_facecolor('#0a0a1a')
        ax.set_facecolor('#0a0a1a')
        times = np.linspace(0, len(samples), len(samples))
        ax.fill_between(times,  samples, -samples, alpha=0.8, color='#ff4b4b')
        ax.fill_between(times,  samples * 0.5, -samples * 0.5, alpha=0.5, color='#f857a6')
        ax.set_xlim(0, len(samples))
        ax.set_ylim(-1.2, 1.2)
        ax.axis('off')
        buf = io.BytesIO()
        plt.tight_layout(pad=0)
        plt.savefig(buf, format='png', facecolor='#0a0a1a', bbox_inches='tight', dpi=150)
        plt.close()
        buf.seek(0)
        return buf
    except Exception:
        return None

# ------------------ LYRICS & VOICE ------------------ #
def generate_lyrics(mood, style, language, tempo, theme):
    prompt = f"""
    Write a high-quality {mood} song in {language}.
    Structure: Title, Verse 1, Chorus, Verse 2, Bridge, Outro.
    Style: {style}, Tempo: {tempo}
    Theme: {theme if theme else "emotional storytelling"}
    Make it cinematic and professional. No brackets or stage directions.
    """
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    return response.choices[0].message.content


def generate_voice(lyrics, language):
    lang_map = {"Hindi": "hi", "Hindi + English": "hi", "Punjabi": "pa", "English": "en"}
    tts = gTTS(text=lyrics, lang=lang_map.get(language, "en"), slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.getvalue()


# ------------------ TABS ------------------ #
tab1, tab2, tab3, tab4 = st.tabs(["🎵 Generate", "💬 Chat Assistant", "📚 Song Library", "📊 Analytics"])

# ========== TAB 1 - GENERATE ========== #
with tab1:
    col1, col2 = st.columns([1.3, 1])

    with col1:
        st.markdown("### 🎛️ Song Settings")
        mood     = st.selectbox("🎭 Mood",     ["Sad", "Love", "Breakup", "Motivation", "Happy", "Angry", "Nostalgic"])
        style    = st.selectbox("🎶 Style",    ["Normal", "Cinematic", "Rap", "Bollywood", "Pop", "R&B"])
        language = st.selectbox("🌐 Language", ["Hindi + English", "English", "Hindi", "Punjabi"])
        tempo    = st.select_slider("🥁 Beat / Tempo", options=["Very Slow", "Slow", "Medium", "Fast", "Very Fast"])
        theme    = st.text_area("📝 Theme (optional)", placeholder="heartbreak, success, memories...", height=100)
        generate_btn = st.button("🚀 Generate Song")

    with col2:
        st.markdown("### 🎯 Quick Stats")
        songs = get_all_songs()
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{len(songs)}</div>
            <div style='color:#aaa'>Songs Created</div>
        </div>
        """, unsafe_allow_html=True)

        if songs:
            moods = [s[2] for s in songs]
            top_mood = max(set(moods), key=moods.count)
            st.markdown(f"""
            <div class='stat-card'>
                <div style='color:#aaa'>🏆 Top Mood</div>
                <div class='stat-number' style='font-size:1.5rem'>{top_mood}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("### 🕓 Recent")
        for song in songs[:3]:
            st.markdown(f"""
            <div class='song-card'>
                <span class='badge badge-mood'>{song[2]}</span>
                <span class='badge badge-style'>{song[3]}</span>
                <span class='badge badge-tempo'>{song[5]}</span>
                <br><small style='color:#888'>🕐 {song[7]}</small>
            </div>
            """, unsafe_allow_html=True)

    if generate_btn:
        try:
            progress = st.progress(0, text="✍️ Writing lyrics...")
            lyrics = generate_lyrics(mood, style, language, tempo, theme)
            save_song(mood, style, language, tempo, theme, lyrics)
            progress.progress(50, text="🎤 Generating voice...")
            voice_bytes = generate_voice(lyrics, language)
            progress.progress(80, text="🎨 Generating waveform...")
            waveform = generate_waveform(voice_bytes)
            progress.progress(100, text="✅ Done!")
            progress.empty()

            st.markdown("---")
            st.markdown("### 🎶 Your Generated Song")
            lyr_col, audio_col = st.columns([1, 1])

            with lyr_col:
                st.markdown("#### 📝 Lyrics")
                st.text_area("", lyrics, height=350)
                st.download_button("💾 Download Lyrics", data=lyrics, file_name="sp_soul_song.txt", mime="text/plain")

            with audio_col:
                st.markdown("#### 🎤 Voice & Waveform")
                st.audio(voice_bytes, format="audio/mp3")
                if waveform:
                    st.image(waveform, caption="🎵 Audio Waveform", use_container_width=True)
                st.download_button("🎵 Download Voice (.mp3)", data=voice_bytes, file_name="sp_soul_voice.mp3", mime="audio/mp3")

            st.markdown(f"""
            <div style='text-align:center; margin-top:20px;'>
                <span class='badge badge-mood'>🎭 {mood}</span>
                <span class='badge badge-style'>🎶 {style}</span>
                <span class='badge badge-tempo'>🥁 {tempo}</span>
                <span class='badge' style='background:rgba(100,149,237,0.2);border:1px solid cornflowerblue;color:cornflowerblue'>🌐 {language}</span>
            </div>
            """, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# ========== TAB 2 - CHATBOT ========== #
with tab2:
    st.markdown("### 💬 Chat with SP Soul AI")
    st.markdown("<p style='color:#aaa'>Ask anything about music, songwriting, get lyrics feedback, or just chat!</p>", unsafe_allow_html=True)

    # Display chat messages
    chat_html = "<div class='chat-container'>"
    for msg in st.session_state.chat_messages:
        if msg["role"] == "user":
            chat_html += f"<div class='chat-user'>👤 {msg['content']}</div>"
        else:
            chat_html += f"<div class='chat-bot'>🎵 {msg['content']}</div>"
    chat_html += "</div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    # Quick suggestion buttons
    st.markdown("**💡 Quick Questions:**")
    qcol1, qcol2, qcol3, qcol4 = st.columns(4)
    with qcol1:
        if st.button("🎤 Tips for writing sad songs"):
            st.session_state.chat_messages.append({"role": "user", "content": "Give me tips for writing sad songs"})
            st.rerun()
    with qcol2:
        if st.button("🎵 How to write a chorus"):
            st.session_state.chat_messages.append({"role": "user", "content": "How do I write a good chorus?"})
            st.rerun()
    with qcol3:
        if st.button("🎶 Bollywood vs Pop style"):
            st.session_state.chat_messages.append({"role": "user", "content": "What is the difference between Bollywood and Pop style songs?"})
            st.rerun()
    with qcol4:
        if st.button("🧠 Improve my lyrics"):
            st.session_state.chat_messages.append({"role": "user", "content": "How can I improve my song lyrics?"})
            st.rerun()

    # Chat input
    chat_col1, chat_col2 = st.columns([5, 1])
    with chat_col1:
        user_input = st.text_input("", placeholder="Ask me anything about music... 🎵", label_visibility="collapsed")
    with chat_col2:
        send_btn = st.button("Send 🚀")

    if send_btn and user_input.strip():
        st.session_state.chat_messages.append({"role": "user", "content": user_input})

        with st.spinner("🎵 Thinking..."):
            messages = [
                {
                    "role": "system",
                    "content": """You are SP Soul Studio AI — a friendly, expert music assistant.
                    You help with songwriting, lyrics feedback, music theory, Bollywood, Hindi songs,
                    rap, pop, and all music styles. You are creative, encouraging, and knowledgeable.
                    Keep responses concise and helpful. Use emojis to make it fun!"""
                }
            ] + [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat_messages]

            response = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                max_tokens=500
            )
            reply = response.choices[0].message.content

        st.session_state.chat_messages.append({"role": "assistant", "content": reply})
        st.rerun()

    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_messages = [
            {"role": "assistant", "content": "Hey! 👋 I'm your SP Soul Studio AI assistant. Ask me anything about music! 🎵"}
        ]
        st.rerun()

# ========== TAB 3 - LIBRARY ========== #
with tab3:
    st.markdown("### 📚 Song Library")
    songs = get_all_songs()

    if not songs:
        st.info("No songs yet! Generate your first song. 🎵")
    else:
        search = st.text_input("🔍 Search songs...")
        for song in songs:
            if search.lower() in str(song).lower() or not search:
                with st.expander(f"🎵 #{song[0]} — {song[2]} | {song[3]} | {song[7]}"):
                    st.markdown(f"""
                    <span class='badge badge-mood'>{song[2]}</span>
                    <span class='badge badge-style'>{song[3]}</span>
                    <span class='badge badge-tempo'>{song[5]}</span>
                    """, unsafe_allow_html=True)
                    st.text_area("Lyrics", song[6], height=200, key=f"lyrics_{song[0]}")
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.download_button("💾 Download", data=song[6], file_name=f"song_{song[0]}.txt", mime="text/plain", key=f"dl_{song[0]}")
                    with col_b:
                        if st.button("🗑️ Delete", key=f"del_{song[0]}"):
                            delete_song(song[0])
                            st.rerun()

# ========== TAB 4 - ANALYTICS ========== #
with tab4:
    st.markdown("### 📊 Analytics")
    songs = get_all_songs()

    if not songs:
        st.info("Generate some songs to see analytics! 🎵")
    else:
        col_a, col_b, col_c = st.columns(3)
        moods  = [s[2] for s in songs]
        styles = [s[3] for s in songs]
        tempos = [s[5] for s in songs]

        with col_a:
            st.markdown("#### 🎭 Mood")
            mood_counts = {m: moods.count(m) for m in set(moods)}
            fig, ax = plt.subplots(figsize=(5, 5))
            fig.patch.set_facecolor('#0a0a1a')
            ax.set_facecolor('#0a0a1a')
            colors = ['#ff4b4b','#f857a6','#a855f7','#3b82f6','#10b981','#f59e0b','#ef4444']
            ax.pie(mood_counts.values(), labels=mood_counts.keys(), colors=colors[:len(mood_counts)], autopct='%1.0f%%', textprops={'color': 'white'})
            st.pyplot(fig); plt.close()

        with col_b:
            st.markdown("#### 🎶 Style")
            style_counts = {s: styles.count(s) for s in set(styles)}
            fig, ax = plt.subplots(figsize=(5, 4))
            fig.patch.set_facecolor('#0a0a1a')
            ax.set_facecolor('#0a0a1a')
            ax.barh(list(style_counts.keys()), list(style_counts.values()), color='#f857a6')
            ax.tick_params(colors='white')
            for spine in ax.spines.values(): spine.set_edgecolor('#333')
            st.pyplot(fig); plt.close()

        with col_c:
            st.markdown("#### 🥁 Tempo")
            tempo_counts = {t: tempos.count(t) for t in set(tempos)}
            fig, ax = plt.subplots(figsize=(5, 4))
            fig.patch.set_facecolor('#0a0a1a')
            ax.set_facecolor('#0a0a1a')
            ax.bar(list(tempo_counts.keys()), list(tempo_counts.values()), color='#38ef7d')
            ax.tick_params(colors='white')
            plt.xticks(rotation=30, ha='right', color='white')
            for spine in ax.spines.values(): spine.set_edgecolor('#333')
            st.pyplot(fig); plt.close()

        st.markdown("---")
        st.markdown(f"#### 📈 Total Songs: **{len(songs)}** &nbsp;|&nbsp; 🏆 Top Mood: **{max(set(moods), key=moods.count)}** &nbsp;|&nbsp; 🎵 Top Style: **{max(set(styles), key=styles.count)}**")

# ------------------ FOOTER ------------------ #
st.markdown("---")
st.markdown("<p style='text-align:center; color:#555'>Built with ❤️ by SP Soul Studio • Powered by Groq + gTTS</p>", unsafe_allow_html=True)