import time
import streamlit as st
import pandas as pd
from sentence_transformers import SentenceTransformer
from percakapan import balas, TOPIK

st.set_page_config(page_title="SehatBot", page_icon="🩺")

st.markdown("""
<style>
.header {background: linear-gradient(135deg, #0f9b8e, #2563eb); color: white;
         padding: 24px; border-radius: 18px; text-align: center; margin-bottom: 20px;}
.header h1 {color: white; margin: 0; padding: 0; font-size: 2rem;}
.header p {margin: 6px 0 0; opacity: .9;}
[data-testid="stChatMessage"] {border-radius: 16px; padding: 14px;
         border: 1px solid rgba(15,155,142,.3);}
.stButton button {width: 100%; border-radius: 20px; border-color: #0f9b8e;}
</style>
<div class="header">
  <h1>🩺 SehatBot</h1>
  <p>Teman tanya informasi kesehatan</p>
</div>
""", unsafe_allow_html=True)

@st.cache_resource
def muat():
    df = pd.read_csv("dataset_chatbot_kesehatan.csv")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    emb = model.encode(df["pertanyaan"].tolist(), normalize_embeddings=True)
    return df, model, emb

df, model, emb = muat()

def cari(teks):
    q = model.encode([teks], normalize_embeddings=True)
    hasil = df.assign(skor=emb @ q[0]).sort_values("skor", ascending=False)
    hasil = hasil.drop_duplicates("intent").head(3)
    return list(zip(hasil["skor"], hasil["pertanyaan"], hasil["jawaban"]))

def ketik(teks):
    for huruf in teks:
        yield huruf
        time.sleep(0.015)   # makin kecil, makin cepat

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []
    st.session_state.state = {}

with st.sidebar:
    st.header("📋 Topik")
    for t in TOPIK:
        st.write("•", t)
    st.info("Hanya informasi umum, bukan pengganti konsultasi dokter.")
    if st.button("🗑️ Hapus obrolan"):
        st.session_state.riwayat = []
        st.session_state.state = {}

avatar = {"user": "🙂", "assistant": "🩺"}
for peran, isi in st.session_state.riwayat:
    st.chat_message(peran, avatar=avatar[peran]).markdown(isi)

# Tombol contoh, hanya muncul di awal
awal = st.empty()
pilihan = None
if not st.session_state.riwayat:
    with awal.container():
        contoh = ["Berapa banyak harus minum air?", "Apa saja gejala dehidrasi?"]
        for kolom, c in zip(st.columns(2), contoh):
            if kolom.button(c):
                pilihan = c

tanya = st.chat_input("Tulis pertanyaan Anda") or pilihan
if tanya:
    awal.empty()
    st.chat_message("user", avatar=avatar["user"]).markdown(tanya)
    jawab = balas(tanya, cari, st.session_state.state)
    with st.chat_message("assistant", avatar=avatar["assistant"]):
        st.write_stream(ketik(jawab))
    st.session_state.riwayat += [("user", tanya), ("assistant", jawab)]

st.caption("⚠️ Untuk keadaan darurat, hubungi 112 atau 119.")
