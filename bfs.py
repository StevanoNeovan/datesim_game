# ============================================================
# bfs.py
# Berisi logika BFS Advisor — si Rayan.
# Rayan tidak spoiler semua jalur, dia cuma kasih
# rekomendasi 1 langkah terbaik berdasarkan hasil BFS.
# ============================================================

from collections import deque


class BFSAdvisor:
    """
    Menjalankan BFS dari posisi player saat ini
    untuk menemukan jalur terpendek menuju goal.
    Hanya merekomendasikan SATU langkah berikutnya
    (seperti teman yang kasih saran, bukan spoiler).
    """

    def __init__(self, graph):
        # Simpan referensi graph supaya bisa dipakai ulang
        self.graph = graph

    def get_recommendation(self, current_node, visited_nodes):
        """
        Jalankan BFS dari current_node.
        Parameter:
            current_node  : string, nama node posisi player sekarang
            visited_nodes : set, node yang sudah dikunjungi player
        Return:
            string  : nama node yang direkomendasikan (1 langkah ke depan)
            None    : kalau tidak ada jalur menuju goal
        """

        # Queue berisi path (list of node), bukan hanya node tunggal
        # Ini supaya kita tahu rute lengkapnya, bukan cuma node berikutnya
        queue = deque()
        queue.append([current_node])

        # seen = node yang sudah masuk queue (beda dari visited player!)
        # Ini mencegah BFS muter-muter di node yang sama
        seen = set(visited_nodes)

        while queue:
            path = queue.popleft()
            node = path[-1]  # Node paling ujung dari path ini

            # Cek semua tetangga dari node ini
            for neighbor in self.graph[node]["neighbors"]:
                if neighbor in seen:
                    continue  # Sudah pernah dicheck, skip

                seen.add(neighbor)
                new_path = path + [neighbor]

                # Kalau ketemu goal, kembalikan langkah PERTAMA setelah posisi sekarang
                # Ini yang bikin Rayan cuma kasih 1 saran, bukan spoiler semua
                if self.graph[neighbor]["is_goal"]:
                    # new_path[0] = current_node (posisi sekarang)
                    # new_path[1] = langkah pertama yang direkomendasikan
                    return new_path[1] if len(new_path) > 1 else None

                # Kalau bukan dead end, masukkan ke queue untuk dieksplorasi
                # Dead end sengaja tidak dimasukkan karena tidak menuju goal
                if not self.graph[neighbor]["is_dead_end"]:
                    queue.append(new_path)

        # Tidak ada jalur ditemukan
        return None

    def get_hint_text(self, current_node, visited_nodes):
        """
        Return teks saran dari Rayan dalam bentuk dialog natural.
        Ini yang ditampilkan di dialog box saat player minta hint.
        """
        rec = self.get_recommendation(current_node, visited_nodes)

        if rec is None:
            return "Kayaknya... aku udah gak bisa bantu banyak\ndari sini, Van. Mungkin emang udah\njalan buntu."

        # Rayan kasih saran tanpa spoiler — dia bilang "coba ini"
        # bukan "karena ini menuju jadian"
        hints = {
            "Nanya Tugas": (
                "Van, trust me. Coba aja nanya tugas dulu.\nKlasik tapi works. Aku udah 'analisa'\nsemuanya, ini jalur paling oke."
            ),
            "Belajar Bersama di CoffeeShop": (
                "Ini kesempatanmu! Ajak dia belajar\nbareng di coffeeshop. Neutral ground,\nsuasana enak. Gas Van!"
            ),
            "Deeptalk": (
                "Jangan bahas tugas melulu. Coba tanya\nhal yang lebih personal. Dengerin dia.\nIni momennya Van, aku yakin."
            ),
            "Jadian": (
                "VAN. Ini saatnya. Aku udah scan semua\nkemungkinan dan ini jalan terbaik.\nOmong sekarang sebelum terlambat!"
            ),
        }

        # Kalau ada teks khusus untuk node rekomendasi, pakai itu
        # Kalau tidak, pakai teks generik
        return hints.get(
            rec,
            f"Menurutku coba '{rec}' deh Van.\nAku udah pikirin ini matang-matang.\nPercaya sama aku!"
        )