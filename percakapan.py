import re

TOPIK = ["Tidur", "Nutrisi", "Aktivitas Fisik", "Demam", "Kesehatan Mental"]
MENU = "Misalnya soal " + ", ".join(TOPIK) + ". Mau mulai dari mana?"

# Sesuaikan ambang ini dengan hasil uji modelmu
YAKIN, RAGU = 0.55, 0.38

# Dicek paling awal, sebelum apa pun
KRISIS = r"bunuh diri|(menyakiti|melukai) diri|(ingin|pengen|pengin|mau) mati|akhiri hidup"
DARURAT = r"sesak (napas|nafas|berat|parah)|nyeri dada|pingsan|kejang|perdarahan hebat"

# Hanya cocok jika SELURUH pesan adalah obrolan
# Salam dibalas sesuai yang diucapkan
SAPA = r"( (kak|min|bot|dok|semua|juga))*"
WAKTU = r"((selamat|slmt|met) )?"
SALAM = [
    (WAKTU + r"(pa+gi+|pgi|pg)", "Selamat pagi!"),
    (WAKTU + r"(si+a+ng+|siank|sing|sng)", "Selamat siang!"),
    (WAKTU + r"(so+re+|sre)", "Selamat sore!"),
    (WAKTU + r"(ma+l+[ae]+m+|mlm|mlem)", "Selamat malam!"),
    (r"(as+alam+u ?\w*|as+alam|as+lm|ass wr wb)( wr wb)?", "Waalaikumsalam!"),
    (r"(ha+i+|ha*y+|hi+|ha+l+o+|he+l+o+|he+y+|pe+rmisi+)", "Halo!"),
]

OBROLAN = [
    (r"ada( (nih|dong|kok|sih|kak|min))*",
     "Boleh, silakan. Apa yang ingin kamu tanyakan?"),
    # "aku mau nanya", "saya punya pertanyaan", "boleh tanya dong"
    (r"((aku|saya|gue|gw|boleh) )*((mau|ingin|pengen|pengin|punya|ada) )*"
     r"(tanya|nanya|bertanya|pertanyaan)( (sesuatu|nih|dong|ya|kak|min|lagi|boleh))*",
     "Boleh, silakan. Apa yang ingin kamu tanyakan?"),
    (r"(hai|hi|halo|hallo|pagi|siang|sore|malam)( kak| min| bot)?",
     "Hai! Ada yang ingin kamu tanyakan seputar kesehatan?"),
    (r"(ada )?(banyak|beberapa)( nih| sih| hal)?",
     "Boleh, kita bahas satu per satu. " + MENU),
    (r"(bingung|gak tahu|nggak tahu|ga tau|entah)( nih| sih)?|apa (aja|saja)( ya)?",
     "Tidak apa-apa. " + MENU),
    (r"(iya|ya|oke|ok|boleh|lanjut)( dong| kak)?",
     "Siap. Tulis pertanyaanmu, ya. " + MENU),
    (r"(makasih|terima kasih|thanks|thank you)( ya| kak)?",
     "Sama-sama! Semoga sehat selalu."),
]

# Keluhan singkat tanpa pertanyaan: (gejala, saran awal, tanda bahaya)
KELUHAN = [
    (r"sakit gigi|gigi(ku)? (sakit|nyeri|ngilu)",
     "Coba kumur dengan air garam hangat, bersihkan gigi dengan lembut, dan buat janji ke dokter gigi.",
     "pipi atau gusi bengkak, demam, susah menelan atau bernapas, atau nyerinya lebih dari dua hari"),
    (r"sakit perut|perut(ku)? (sakit|nyeri|mules)",
     "Coba istirahat dan minum air sedikit-sedikit.",
     "nyerinya berat, menetap, atau makin parah, muntah terus, demam tinggi, perut kaku, atau ada darah"),
    (r"sakit kepala|pusing|kepala(ku)? (sakit|nyeri|pusing)",
     "Coba istirahat di tempat tenang, minum air, dan makan kalau belum makan.",
     "muncul mendadak sangat hebat, setelah benturan, atau disertai lemah sebelah, bicara pelo, atau leher kaku"),
    (r"demam|meriang",
     "Istirahat, minum yang cukup, dan pantau suhu. Untuk bayi di bawah 3 bulan bersuhu 38°C atau lebih, segera bawa ke dokter.",
     "demam tinggi, tidak kunjung turun, atau disertai sesak, kejang, kebingungan, atau leher kaku"),
    (r"diare|mencret",
     "Minum oralit sesuai petunjuk kemasan dan tetap makan semampunya.",
     "ada darah pada tinja, demam tinggi, sangat lemas, atau jarang buang air kecil"),
    (r"batuk|pilek|flu",
     "Istirahat dan perbanyak minum. Minuman hangat bisa membuat lebih nyaman.",
     "sesak, nyeri dada, batuk darah, demam berkepanjangan, atau makin parah"),
]
AWAL = r"((aku|saya|gue|gw) )?((lagi|sedang) )?"
AKHIR = r"( (nih|banget|sekali|dong|kak|min))*"

# Obrolan tambahan
OBROLAN += [
    (r"((nama (kamu|mu|anda)|namamu)( siapa)?|siapa (nama )?(kamu|mu|anda)|siapa namamu|(kamu|anda) siapa)( sih| ya)?",
     "Aku SehatBot, chatbot informasi kesehatan. Ada yang ingin kamu tanyakan?"),
    (r"(kamu |anda )?(bisa (apa|bantu apa)( aja| saja)?|fungsi(mu| kamu) apa)( sih| ya)?",
     "Aku bisa memberi informasi kesehatan umum. " + MENU),
    (r"(apa kabar|gimana kabar(mu| kamu)?)( kak| min| bot)?",
     "Baik, terima kasih! Ada yang ingin kamu tanyakan seputar kesehatan?"),
    (r"(bye|dadah|sampai jumpa|udah|sudah)( ya| kak| dulu)*",
     "Sampai jumpa, jaga kesehatan ya!"),
    (r"(wk)+w?|(ha){2,}h?|(he){2,}h?|test?|tes",
     "Hehe, aku siap membantu. " + MENU),
]

# Kata penanda topik kesehatan
SEHAT = (r"\b(sakit|nyeri|sehat|kesehatan|obat|dokter|demam|batuk|pilek|flu|pusing|mual|muntah|"
         r"diare|luka|darah|tidur|begadang|makan|makanan|minum|minuman|gizi|nutrisi|diet|vitamin|"
         r"olahraga|stres|cemas|sedih|kulit|mata|gigi|perut|kepala|badan|tubuh|napas|jantung|"
         r"hidung|hamil|anak|bayi|air|cairan|dehidrasi|lelah|capek|lemas|gatal|alergi|kejang|"
         r"mimisan|berat badan)(ku|mu|nya)?\b")

def balas(pesan, cari, state):
    """cari(teks) -> [(skor, pertanyaan, jawaban), ...] urut dari skor tertinggi"""
    teks = re.sub(r"[^\w\s]", " ", pesan.lower())
    teks = " ".join(teks.split())

    if re.search(KRISIS, teks):
        return ("Aku ikut prihatin kamu sedang merasakan ini. Tolong jangan sendirian: "
                "hubungi orang yang kamu percaya sekarang, telepon 112 atau 119, "
                "atau datang ke IGD terdekat.")
    if re.search(DARURAT, teks):
        peringatan = ("Jika ini sedang terjadi, segera hubungi 112 atau 119 "
                      "atau pergi ke IGD.")
        hasil = cari(teks)
        if hasil and hasil[0][0] >= YAKIN:
            return peringatan + "\n\n" + hasil[0][2]
        return peringatan

    # Pengguna memilih nomor dari saran sebelumnya
    saran = state.pop("saran", None)
    if saran and len(saran) == 1 and teks in ("ya", "iya"):
        return saran[0][2]
    if saran and teks.isdigit() and 1 <= int(teks) <= len(saran):
        return saran[int(teks) - 1][2]

    for pola, salam in SALAM:
        if re.fullmatch("(" + pola + ")" + SAPA, teks):
            return salam + " Ada yang ingin kamu tanyakan seputar kesehatan?"

    for pola, jawaban in OBROLAN:
        if re.fullmatch(pola, teks):
            return jawaban

    for gejala, saran_awal, bahaya in KELUHAN:
        if re.fullmatch(AWAL + "(" + gejala + ")" + AKHIR, teks):
            return (f"Semoga lekas membaik. {saran_awal}\n\n"
                    f"Segera periksa ke dokter jika {bahaya}.\n\n"
                    "Aku tidak bisa mendiagnosis, jadi kalau keluhannya mengganggu, "
                    "konsultasikan ke tenaga kesehatan.")

    hasil = cari(teks)
    # Keluhan yang belum terdaftar dan tidak ada jawaban yang cocok
    if ((not hasil or hasil[0][0] < YAKIN)
            and not re.search(r"\b(apa|kenapa|mengapa|gimana|bagaimana|kapan)\b", teks)
            and re.match(r"((aku|saya|gue|gw) )?((lagi|sedang) )?(sakit|nyeri) \w+"
                         r"|((aku|saya) )?\w+ (ku |saya )?(sakit|nyeri)\b", teks)):
        return ("Semoga lekas membaik. Aku belum punya informasi khusus untuk keluhan itu. "
                "Sebaiknya periksakan ke dokter atau puskesmas, apalagi kalau nyerinya berat, "
                "makin parah, atau disertai demam atau bengkak.")
    skor = hasil[0][0] if hasil else 0
    if skor >= YAKIN:
        state["gagal"] = 0
        return hasil[0][2]
    if skor >= RAGU and re.search(SEHAT, teks):
        state["saran"] = [h for h in hasil[:3] if h[0] >= RAGU]
        if len(state["saran"]) == 1:
            return (f"Apakah maksud kamu: \"{state['saran'][0][1]}\"\n\n"
                    "Balas \"ya\", atau tulis pertanyaanmu dengan lebih lengkap.")
        daftar = "\n".join(f"{i}. {h[1]}" for i, h in enumerate(state["saran"], 1))
        return f"Apakah maksud kamu salah satu ini?\n\n{daftar}\n\nBalas dengan nomornya."

    state["gagal"] = state.get("gagal", 0) + 1
    if state["gagal"] >= 2:
        return ("Sepertinya informasi itu belum aku punya. Untuk keluhanmu, "
                "sebaiknya tanyakan ke dokter atau puskesmas terdekat.")
    return "Aku belum paham maksudmu. Bisa ceritakan lebih spesifik? " + MENU
