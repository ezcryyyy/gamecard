import streamlit as st
import random
import os

# 1. ตั้งค่าหน้าตาของเว็บให้รองรับมือถือและเป็นธีม Dark Mode มินิมอลเหมือนต้นฉบับ
st.set_page_config(page_title="NotniamBro! dammm", layout="centered", initial_sidebar_state="collapsed")

# 2. ใส่ CSS เพื่อตกแต่งสไตล์ปุ่ม การ์ด และสีสันแยกตามการ์ด A B C ให้เหมือน Tkinter เป๊ะๆ
st.markdown("""
    <style>
    .main { background-color: #1c1e24; color: #f1f2f6; }
    
    /* สไตล์กล่องคำถามหลัก */
    .big-question {
        font-size: 28px !important;
        font-weight: bold;
        text-align: center;
        background-color: #242831;
        padding: 35px;
        border-radius: 15px;
        border: 2px solid #4c566a;
        margin-bottom: 20px;
        color: #f1f2f6;
    }
    
    /* สไตล์สำหรับการ์ดแต่ละใบ */
    div.stButton > button {
        font-size: 20px !important;
        height: 120px !important;
        width: 100% !important;
        border-radius: 12px !important;
        font-weight: bold !important;
    }
    
    /* ปุ่ม NEXT ROUND สีชมพูเด่น */
    .next-btn button {
        background-color: #ff6b81 !important;
        color: white !important;
        font-size: 18px !important;
        height: 50px !important;
    }
    </style>
""", unsafe_allow_html=True)

# 📌 โครงสร้างชื่อหมวดหมู่พร้อมไอคอน
categories = {
    "🌱 Life": "Card_Life.txt",
    "🔞 18+": "Card_18Plus.txt",
    "😂 Funny": "Card_Funny.txt",
    "🧐 Trivia": "Card_Trivia.txt",
    "💬 Deep Talk": "Card_DeepTalk.txt",
    "🔀 Mixed": "Card_Mixed.txt"
}

# กำหนดสีและการ์ด 3 ใบ (A=ชมพูหวาน / B=เขียวมิ้นต์ละมุน / C=ฟ้าพาสเทล)
card_configs = [
    {"label": "🌸  A  🌸", "bg": "#2d1f2d", "fg": "#fda7df"}, 
    {"label": "🌿  B  🌿", "bg": "#1e2d24", "fg": "#a3cb38"}, 
    {"label": "💧  C  💧", "bg": "#1f273d", "fg": "#12cbd6"}  
]

# --- ระบบ Session State (จำสถานะเกมและตัวแปรหลัก) ---
if "cards" not in st.session_state:
    st.session_state.cards = []
if "display_pool" not in st.session_state:
    st.session_state.display_pool = ["", "", ""]
if "opened_cards" not in st.session_state:
    st.session_state.opened_cards = [False, False, False]
if "current_category" not in st.session_state:
    st.session_state.current_category = "🔀 Mixed"
if "selected_question" not in st.session_state:
    st.session_state.selected_question = "เลือกการ์ดด้านล่างเพื่อเริ่มสนุกกันเลย!"
if "active_trivia_answer" not in st.session_state:
    st.session_state.active_trivia_answer = ""
if "reveal" not in st.session_state:
    st.session_state.reveal = False

def load_category(cat_name):
    st.session_state.current_category = cat_name
    filename = categories[cat_name]
    
    # ดึงข้อมูลจากไฟล์ .txt จริงเหมือนในโค้ดคอมพิวเตอร์
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
        cards = list(dict.fromkeys(lines))
        random.shuffle(cards)
        st.session_state.cards = cards
        shuffle_deck(clear_screen=False)
    else:
        # ระบบป้องกันไฟล์ล่ม (Fallback) หากยังไม่ได้อัปโหลดไฟล์ขึ้นเว็บ
        st.session_state.selected_question = f"⚠️ ไม่พบไฟล์ {filename} กรุณาตรวจสอบบน GitHub น้า!"
        st.session_state.cards = []

def shuffle_deck(clear_screen=True):
    st.session_state.opened_cards = [False, False, False]
    if len(st.session_state.cards) >= 3:
        st.session_state.display_pool = [st.session_state.cards.pop(0) for _ in range(3)]
    else:
        st.warning("🎉 เล่นครบทุกคำถามในหมวดนี้แล้ว ระบบกำลังรีเซ็ตสุ่มให้ใหม่น้า!")
        load_category(st.session_state.current_category)
        return
        
    if clear_screen:
        st.session_state.selected_question = "🍭 เลือกการ์ดคำถามด้านล่างได้เลย!"
        st.session_state.active_trivia_answer = ""
        st.session_state.reveal = False

# --- ส่วนแสดงผลบนหน้าจอ (UI) ---
st.title("💓Eiei-by.niamGPT")

# 🕒 ส่วนของระบบจับเวลา (ประยุกต์ใช้สำหรับการเล่นบนหน้าเว็บ)
st.write("### ⏱️ TIME PER QUESTION:")
timer_seconds = st.number_input("ตั้งเวลาตอบต่อข้อ (วินาที)", min_value=5, max_value=300, value=30, step=5)

# แถวปุ่มเลือกหมวดหมู่สไตล์มินิมอล
st.write("📂 **เลือกหมวดหมู่เกม:**")
cat_cols = st.columns(3)
for idx, cat_name in enumerate(categories.keys()):
    with cat_cols[idx % 3]:
        if st.button(cat_name.upper(), key=f"cat_{idx}"):
            load_category(cat_name)

st.write(f"🧁 **โหมดปัจจุบัน:** {st.session_state.current_category.upper()} | 🎈 เหลือคำถามอีก: {len(st.session_state.cards)} ข้อ")

# 🍯 กล่องแสดงคำถามหลัก
st.markdown(f'<div class="big-question">{st.session_state.selected_question}</div>', unsafe_allow_html=True)

# 💡 ปุ่มเฉลยคำตอบ (REVEAL) จะโผล่มาเฉพาะเมื่อเล่นโหมด Trivia และมีการเปิดการ์ดแล้ว
if "Trivia" in st.session_state.current_category and st.session_state.active_trivia_answer:
    if st.button("💡 REVEAL TRIVIA ANSWER (เฉลยคำตอบ)", type="secondary"):
        st.session_state.reveal = True
    if st.session_state.reveal:
        st.success(f"⭐ เฉลยคำตอบ: {st.session_state.active_trivia_answer} ⭐")

# 🃏 ปุ่มการ์ด 3 ใบแยกตามสีพาสเทลเดิม (🌸 A 🌸 / 🌿 B 🌿 / 💧 C 💧)
st.write("🃏 **กล่องการ์ดคำถาม:**")
card_cols = st.columns(3)
for i in range(3):
    with card_cols[i]:
        # เช็กสถานะว่าการ์ดใบนี้ถูกเปิดไปแล้วหรือยัง
        if st.session_state.opened_cards[i]:
            st.button("✨ OPENED ✨", key=f"card_{i}", disabled=True)
        else:
            if st.button(card_configs[i]["label"], key=f"card_{i}"):
                raw_text = st.session_state.display_pool[i]
                st.session_state.opened_cards[i] = True
                
                # แยกคำถามและเฉลยออกจากกันด้วยสัญลักษณ์ //
                if "//" in raw_text:
                    q, a = raw_text.split("//")
                else:
                    q, a = raw_text, "กล่องนี้ไม่มีคำถามประเภท Trivia จ้า"
                
                st.session_state.selected_question = q
                st.session_state.active_trivia_answer = a
                st.rerun()

st.markdown("---")
# ปุ่ม NEXT ROUND ขนาดใหญ่ด้านล่าง
st.markdown('<div class="next-btn">', unsafe_allow_html=True)
if st.button("NEXT ROUND ➔", key="next_round_btn"):
    shuffle_deck(clear_screen=True)
    st.rerun()
st.markdown('</div>', unsafe_allow_html=True)