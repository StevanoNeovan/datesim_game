# ============================================================
# data/graph.py
# FORMAT DIALOG ENTRY:
#   "speaker" : CHAR_VANO        <- wajib
#   "text"    : "Teks..."        <- wajib
#   "expr"    : "happy"          <- ekspresi (default: "neutral")
#   "bg"      : "coffeeshop"     <- ganti background (opsional)
#
# EKSPRESI VANO:
#   neutral, happy, sad, serious, confused, surprised,
#   call, holdingphone, purpose
#   + versi arah: neutral_left, happy_left, sad_right,
#     serious_left, confused_right, surprised_right,
#     call_right, holdingphone_right
#
# EKSPRESI DAVINA:
#   neutral, happy, shy, excited, aversion, dejection, holdingp
#
# EKSPRESI RAYAN:
#   neutral, happy, sad, serious, call
# ============================================================

CHAR_VANO   = "Vano"
CHAR_DAVINA = "Davina"
CHAR_RAYAN  = "Rayan"
NARRATOR    = "..."

GRAPH = {

    "Kenalan": {
        "neighbors": ["Reply Story Instagram", "Nanya Tugas", "Satu Organisasi"],
        "location": "kampus",
        "dialog": [
            # Vano bengong sendirian sebelum Rayan datang
            # "show" memaksa Vano tampil meski ini beat narrator
            {"speaker": NARRATOR, "text": "Semester baru. Koridor Gedung A, 08.15 pagi.",
             "show": [{"char": CHAR_VANO, "expr": "neutral"}]},
            {"speaker": NARRATOR, "text": "Di antara kerumunan mahasiswa baru,\nkamu lihat seseorang berdiri di depan\npapan pengumuman.",
             "show": [{"char": CHAR_VANO, "expr": "neutral"}]},
            # Rayan masuk dari kiri, Vano masih di kanan
            {"speaker": CHAR_RAYAN, "text": "Van. Van! Hei, kamu kenapa bengong\ndi tengah jalan gini?",
             "expr": "happy",
             "voice": "van"},               # Voice: assets/sounds/voice/rayan/van.ogg
            {"speaker": CHAR_VANO, "text": "Eh? Nggak, nggak apa-apa.\nSiapa itu, Yan?",
             "expr": "confused_right"},
            {"speaker": CHAR_RAYAN, "text": "Oh, itu Davina. Anak Informatika juga.\nKatanya pindahan dari Bandung.\nKenapa, tertarik?",
             "expr": "serious"},
            {"speaker": CHAR_VANO, "text": "Nggak. Nggak sama sekali.",
             "expr": "neutral_left"},
            {"speaker": CHAR_VANO, "text": "...mungkin.",
             "expr": "neutral_left"},
            # Narrator akhir — dua karakter tetap tampil, keduanya inactive
            {"speaker": NARRATOR, "text": "Gimana caramu mulai pendekatan?",
             "show": [
                 {"char": CHAR_RAYAN, "expr": "serious"},
                 {"char": CHAR_VANO,  "expr": "neutral_left"},
             ]},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Reply Story Instagram": {
        "neighbors": ["Gombal", "Bahas Hobi"],
        "location": "kamarVano",
        "dialog": [
            # kamarVano Vano — Vano sendirian scroll Instagram
            {"speaker": NARRATOR, "text": "Malam itu. Kamu rebahan scroll Instagram\nsambil pura-pura nggak nyariin profilenya.",
             "show": [{"char": CHAR_VANO, "expr": "neutral"}]},
            {"speaker": CHAR_VANO, "text": "...nggak sengaja nemu. Serius.",
             "expr": "neutral",
             "show": [{"char": CHAR_VANO, "expr": "neutral"}]},
            {"speaker": NARRATOR, "text": "Story Davina: foto kucing belang di depan\nGedung Rektorat. Caption: 'my campus\nbestie hehe'.",
             "show": [{"char": CHAR_VANO, "expr": "neutral"}]},
            {"speaker": CHAR_VANO, "text": "Oke. Ini momen. Kalau nggak reply\nsekarang, kapan lagi?",
             "expr": "purpose"},
            # Rayan tiba-tiba muncul
            {"speaker": CHAR_RAYAN, "text": "Van, aku tau kamu mau reply.\nTolong, JANGAN gombal.\nBahas aja kucingnya.",
             "expr": "serious"},
            {"speaker": CHAR_VANO, "text": "Iya iya, aku tau...",
             "expr": "neutral"},
            {"speaker": NARRATOR, "text": "Kamu mau reply apa?",
             "show": [
                 {"char": CHAR_RAYAN, "expr": "serious"},
                 {"char": CHAR_VANO,  "expr": "neutral"},
             ]},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Gombal": {
        "neighbors": [],
        "location": "kamarVano",
        "dialog": [
            {"speaker": CHAR_VANO,   "text": "'Kalau kamu bintang, aku mau jadi langit\nbiar bisa selalu ada di sekitarmu...'",
             "expr": "happy"},
            {"speaker": NARRATOR,    "text": "Terkirim."},
            {"speaker": NARRATOR,    "text": "..."},
            {"speaker": NARRATOR,    "text": "Dia screenshot.\nLalu kirim ke grup 'Wkwkwk Hall of Fame'."},
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "surprised"},
            {"speaker": CHAR_RAYAN,  "text": "Van.\nAku bilang apa tadi.",
             "expr": "sad"},
        ],
        "is_dead_end": True,
        "is_goal": False,
    },

    "Bahas Hobi": {
        "neighbors": ["Teman Chat"],
        "location": "kamarVano",
        "dialog": [
            # kamarVano Vano — dia lagi rebahan, Rayan di sampingnya
            {"speaker": CHAR_VANO, "text": "'Ih kucing kampus yang belang?\nAku sering liat dia tidur di depan Lab B!'",
             "expr": "happy",
             "show": [
                 {"char": CHAR_RAYAN, "expr": "neutral"},
                 {"char": CHAR_VANO,  "expr": "happy"},
             ]},
            {"speaker": NARRATOR, "text": "Tiga menit kemudian...",
             "show": [
                 {"char": CHAR_RAYAN, "expr": "neutral"},
                 {"char": CHAR_VANO,  "expr": "neutral"},
             ]},
            # Ganti ke kamarVano Davina — clear semua, Davina masuk sendiri
            {"speaker": CHAR_DAVINA, "text": "'IYA KAN! Namanya Kacang!\nDia favorit aku hehe'",
             "expr": "excited",
             "bg": "kamarDavina",
             "clear": True,
             "voice": "iyakan"},            # Voice: assets/sounds/voice/davina/iyakan.ogg
            # Balik ke kamarVano Vano — clear lagi, Vano + Rayan masuk
            {"speaker": CHAR_VANO, "text": "Oke. Dia reply. Ini bagus.\nIni sangat bagus.",
             "expr": "happy",
             "bg": "kamarVano",
             "clear": True,
             "show": [
                 {"char": CHAR_RAYAN, "expr": "happy"},
                 {"char": CHAR_VANO,  "expr": "happy"},
             ]},
            # kamarVano Davina lagi — Davina balas
            {"speaker": CHAR_DAVINA, "text": "'Eh kamu asik juga ya ngobrolnya!\nJarang ada yang suka kucing juga.'",
             "expr": "happy",
             "bg": "kamarDavina",
             "clear": True},
            # Narrator akhir — di kamarVano Davina, Davina masih tampil
            {"speaker": NARRATOR, "text": "Tapi... obrolan tetap seputar kucing.\nBelum ada yang lebih dari itu.",
             "show": [{"char": CHAR_DAVINA, "expr": "neutral"}]},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Teman Chat": {
        "neighbors": [],
        "location": "kamarDavina",
        "dialog": [
            # kamarVano Davina — Davina chat
            {"speaker": NARRATOR, "text": "Seminggu berlalu. Kalian sering chat,\ntapi topiknya nggak pernah jauh dari\nKacang dan kucing-kucing lain.",
             "show": [{"char": CHAR_DAVINA, "expr": "happy"}]},
            {"speaker": CHAR_DAVINA, "text": "'Van, kamu udah kayak temen lama deh!\nNanti kalau aku butuh temen cerita\nsoal kucing, aku chat kamu ya!'",
             "expr": "happy"},
            # Balik ke kamarVano Vano — Vano baca chat, Rayan di sampingnya
            {"speaker": CHAR_VANO, "text": "...",
             "expr": "sad",
             "bg": "kamarVano",
             "clear": True,
             "show": [
                 {"char": CHAR_RAYAN, "expr": "neutral"},
                 {"char": CHAR_VANO,  "expr": "sad"},
             ]},
            {"speaker": CHAR_RAYAN, "text": "Teman curhat soal kucing, Van.\nBukan yang kamu harapin kan.",
             "expr": "sad"},
        ],
        "is_dead_end": True,
        "is_goal": False,
    },

    "Nanya Tugas": {
        "neighbors": ["Dicuekin", "Belajar Bersama di CoffeeShop"],
        "location": "kampus",
        "dialog": [
            {"speaker": CHAR_RAYAN,  "text": "Oke Van, dengerin aku.\nCara paling aman: nanya tugas.\nKlasik, tapi proven works.",
             "expr": "serious"},
            {"speaker": CHAR_VANO,   "text": "Nanya tugas? Serius, Yan?\nKita udah semester tiga.",
             "expr": "confused"},
            {"speaker": CHAR_RAYAN,  "text": "Justru itu. Makin susah tugasnya,\nmakin masuk akal kamu nanya.\nLogic-nya sempurna.",
             "expr": "happy"},
            {"speaker": NARRATOR,    "text": "Kamu buka WhatsApp. Cari nama Davina.\nJari hover di atas keyboard."},
            {"speaker": CHAR_VANO,   "text": "'Halo Davina, maaf ganggu.\nMau nanya soal tugas Strukdat\nyang minggu ini boleh?'",
             "expr": "holdingphone"},
            {"speaker": NARRATOR,    "text": "Terkirim. Kamu tutup HP.\nTerus buka lagi dua detik kemudian."},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Dicuekin": {
        "neighbors": [],
        "location": "kamarVano",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Satu jam berlalu."},
            {"speaker": NARRATOR,    "text": "Dua jam."},
            {"speaker": NARRATOR, "text": "Pesan kamu: centang dua biru.\nTidak ada balasan.",
             "sfx": "notif"},                 # SFX notif saat lihat read receipt
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "sad"},
            {"speaker": NARRATOR,    "text": "Besoknya dia posting story:\n'some people just need to learn\nwhen not to disturb others :)'"},
            {"speaker": CHAR_RAYAN,  "text": "Bro. Mungkin timingnya kurang tepat.\nGimana pun, ini bukan akhir dunia.",
             "expr": "sad"},
        ],
        "is_dead_end": True,
        "is_goal": False,
    },

    "Belajar Bersama di CoffeeShop": {
        "neighbors": ["Debat Teori", "Deeptalk"],
        "location": "kamarVano",
        "dialog": [
            {"speaker": CHAR_DAVINA, "text": "'Oh soal BFS? Aku juga lagi stuck\nitu sebenernya. Belajar bareng\nyuk, di CoffeeShop Selatan?'",
             "expr": "happy"},
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "surprised"},
            {"speaker": CHAR_VANO,   "text": "Iya. Boleh banget.",
             "expr": "happy"},
            {"speaker": NARRATOR,    "text": "Sabtu sore. CoffeeShop Selatan.\nKamu datang 15 menit lebih awal\ndan pesan meja yang 'strategis'.",
             "bg": "coffeeshop"},
            {"speaker": CHAR_RAYAN,  "text": "...kenapa kamu WhatsApp aku foto\nmeja yang kamu pilih minta feedback?",
             "expr": "call"},
            {"speaker": CHAR_VANO,   "text": "Diem.",
             "expr": "serious"},
            {"speaker": NARRATOR,    "text": "Davina datang. Duduk di depanmu.\nLaptop dibuka. Kopi dipesan.\nObrolan mulai mengalir..."},
            {"speaker": NARRATOR,    "text": "Gimana kamu isi waktu belajar ini?"},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Debat Teori": {
        "neighbors": [],
        "location": "coffeeshop",
        "dialog": [
            {"speaker": CHAR_VANO,   "text": "'Eh tapi sebenernya kompleksitas BFS\nitu O(V+E) bukan O(V*E) lho.\nBeda banget implikasinya.'",
             "expr": "serious"},
            {"speaker": CHAR_DAVINA, "text": "'Iya aku tau, tapi maksudku dalam\nkasus sparse graph—'",
             "expr": "neutral"},
            {"speaker": CHAR_VANO,   "text": "'Sparse graph justru makin efisien\nkarena E-nya kecil relatif ke V,\njadi—'",
             "expr": "serious"},
            {"speaker": NARRATOR,    "text": "Dua jam berlalu.\nKopi sudah dingin.\nDavina nguap untuk keempat kalinya."},
            {"speaker": CHAR_DAVINA, "text": "'Makasih ya udah nemenin belajar...\nAku kayaknya harus pulang deh.'",
             "expr": "dejection"},
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "sad"},
            {"speaker": CHAR_RAYAN,  "text": "Van. Dia bilang 'nemenin belajar'.\nBeda tipis tapi beda banget.",
             "expr": "sad"},
        ],
        "is_dead_end": True,
        "is_goal": False,
    },

    "Deeptalk": {
        "neighbors": ["Jadian"],
        "location": "coffeeshop",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Tugas sudah selesai sejak sejam lalu.\nTapi kalian masih di sini."},
            {"speaker": CHAR_DAVINA, "text": "'Van... kalau kamu nggak jadi programmer,\nkamu mau jadi apa?'",
             "expr": "neutral"},
            {"speaker": CHAR_VANO,   "text": "Pertanyaan yang berat.\nKamu diam sebentar.",
             "expr": "confused"},
            {"speaker": CHAR_VANO,   "text": "'Mungkin... nulis? Entah kenapa\naku selalu suka nyusun kata-kata.\nCuma nggak pernah berani ngakuin.'",
             "expr": "neutral"},
            {"speaker": CHAR_DAVINA, "text": "'Serius? Aku juga!\nAku pengen jadi ilustrator sebenernya.\nTapi papa maunya aku di IT.'",
             "expr": "excited"},
            {"speaker": NARRATOR,    "text": "Coffeeshop mulai sepi.\nLampu temaram. Hujan rintik di luar."},
            {"speaker": CHAR_DAVINA, "text": "'Aneh ya, kita baru kenal tapi\naku ngerasa nyaman banget\ncerita sama kamu.'",
             "expr": "shy"},
            {"speaker": CHAR_VANO,   "text": "Jantung kamu loncat.\nIni momen yang berbeda.",
             "expr": "surprised"},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Jadian": {
        "neighbors": [],
        "location": "taman",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Kalian jalan keluar bareng.\nBerhenti di taman kecil depan coffeeshop."},
            {"speaker": CHAR_VANO,   "text": "Davina... ada yang mau aku bilang.",
             "expr": "serious"},
            {"speaker": CHAR_DAVINA, "text": "'Hm? Apa?'",
             "expr": "neutral"},
            {"speaker": CHAR_VANO,   "text": "Aku suka sama kamu.\nDari pertama kita ketemu di koridor itu.\nSerius.",
             "expr": "purpose"},
            {"speaker": NARRATOR,    "text": "Hening."},
            {"speaker": NARRATOR,    "text": "Angin berhenti sebentar.\nSeperti dunia ikut nunggu jawabannya."},
            {"speaker": CHAR_DAVINA, "text": "'...Aku juga, Van.\nDari lama.'",
             "expr": "shy"},
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "surprised"},
            {"speaker": CHAR_VANO,   "text": "Beneran?",
             "expr": "happy"},
            {"speaker": NARRATOR,    "text": "Selamat.\nKamu menemukan jalur terpendek\nmenuju hatinya."},
        ],
        "is_dead_end": False,
        "is_goal": True,
    },

    "Satu Organisasi": {
        "neighbors": ["Berangkat Rapat Bareng", "Satu Kepanitiaan"],
        "location": "kampus",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Open recruitment HMTI.\nKamu scroll listnya nggak sengaja."},
            {"speaker": CHAR_VANO,   "text": "Davina Ramadhani...\nnama yang sama.",
             "expr": "surprised"},
            {"speaker": CHAR_RAYAN,  "text": "Bro. Itu Davina.\nDia daftar HMTI juga.\nIni rejeki namanya.",
             "expr": "happy"},
            {"speaker": CHAR_VANO,   "text": "Mungkin kebetulan.",
             "expr": "confused"},
            {"speaker": CHAR_RAYAN,  "text": "Atau mungkin semesta shipping kalian.\nGimana mau dimanfaatin?",
             "expr": "serious"},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Berangkat Rapat Bareng": {
        "neighbors": ["Dianggap Gojek"],
        "location": "kampus",
        "dialog": [
            {"speaker": CHAR_VANO,   "text": "'Dav, kamu naik apa ke rapat?\nKebetulan aku juga mau ke sana,\nbisa bareng kalau mau.'",
             "expr": "happy"},
            {"speaker": CHAR_DAVINA, "text": "'Oh, naik motor? Boleh deh!\nRumahku di Jalan Veteran, searah kan?'",
             "expr": "happy"},
            {"speaker": CHAR_VANO,   "text": "Jalan Veteran itu berlawanan arah.\nTapi kamu sudah terlanjur bilang iya.",
             "expr": "confused"},
            {"speaker": CHAR_RAYAN,  "text": "Van.\nKamu baik banget sih.",
             "expr": "serious"},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Dianggap Gojek": {
        "neighbors": [],
        "location": "kampus",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Seminggu kemudian."},
            {"speaker": CHAR_DAVINA, "text": "'Van, rapat besok jadi kan?\nBtw bisa anteerin aku pulang juga?\nRumahku cuma 40 menit kok.'",
             "expr": "happy"},
            {"speaker": NARRATOR,    "text": "Sebulan kemudian.\nKamu resmi jadi driver pribadi gratis."},
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "sad"},
            {"speaker": CHAR_RAYAN,  "text": "Bro. Kamu baik, tapi dia\ncuma lihat kamu sebagai\nsolusi transportasi.",
             "expr": "sad"},
        ],
        "is_dead_end": True,
        "is_goal": False,
    },

    "Satu Kepanitiaan": {
        "neighbors": ["Diskusi"],
        "location": "kampus",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Pengumuman divisi kepanitiaan seminar\nfakultas keluar."},
            {"speaker": CHAR_RAYAN,  "text": "VAN. Kamu sama Davina\nsatu divisi Acara.\nBRO.",
             "expr": "happy"},
            {"speaker": CHAR_VANO,   "text": "Serius?",
             "expr": "surprised"},
            {"speaker": CHAR_RAYAN,  "text": "Ini kesempatan emas.\nKalian bakal sering meeting bareng—",
             "expr": "happy"},
            {"speaker": CHAR_VANO,   "text": "Iya Yan, aku ngerti.\nMakasih.",
             "expr": "happy"},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Diskusi": {
        "neighbors": ["Teman Diskusi"],
        "location": "kampus",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Minggu ketiga kepanitiaan."},
            {"speaker": CHAR_DAVINA, "text": "'Van, konsep acaranya menurutmu\nlebih bagus indoor atau outdoor?'",
             "expr": "neutral"},
            {"speaker": NARRATOR,    "text": "Kamu kasih pendapat.\nDia dengerin serius.\nMatanya fokus ke kamu."},
            {"speaker": CHAR_DAVINA, "text": "'Iya bener banget. Aku setuju.\nKamu selalu punya sudut pandang\nyang beda deh, Van.'",
             "expr": "happy"},
            {"speaker": CHAR_VANO,   "text": "Momen ini terasa dekat.\nTapi... hanya soal kepanitiaan.",
             "expr": "sad"},
        ],
        "is_dead_end": False,
        "is_goal": False,
    },

    "Teman Diskusi": {
        "neighbors": [],
        "location": "kampus",
        "dialog": [
            {"speaker": NARRATOR,    "text": "Seminar selesai. Sukses besar."},
            {"speaker": CHAR_DAVINA, "text": "'Van! Makasih banyak ya udah jadi\npartner diskusi terbaik aku!\nKamu the best deh!'",
             "expr": "excited"},
            {"speaker": CHAR_VANO,   "text": "...",
             "expr": "sad"},
            {"speaker": CHAR_DAVINA, "text": "'Aku mau daftar kepanitiaan lagi\nsemester depan. Kamu mau jadi\npartner lagi?'",
             "expr": "happy"},
            {"speaker": CHAR_RAYAN,  "text": "Partner kepanitiaan, Van.\nBukan partner hidup.\nBeda.",
             "expr": "sad"},
        ],
        "is_dead_end": True,
        "is_goal": False,
    },
}

START_NODE = "Kenalan"
GOAL_NODE  = "Jadian"