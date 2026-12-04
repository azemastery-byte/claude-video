# Nota: penyelarasan audio (Kak Sha)

Trek audio dalam `live.mp4` ada jurang kecil di antara ~2500 s dan ~2900 s.
Fail `audio16k.wav` yang asal dinyahkod tanpa mengikut timestamp, jadi selepas titik itu ia
lebih awal ~0.5 s berbanding video. Akibatnya, titik potong yang dikira daripada fail itu
jatuh di tengah perkataan dalam render.

Pembetulan: audio analisis dijana semula dengan timestamp dikekalkan:

    ffmpeg -i live.mp4 -vn -af "aresample=async=1:first_pts=0" -ac 1 -ar 16000 audio16k.wav

Offset disemak di 10 titik sepanjang video dan semuanya di bawah 15 ms.
`transcript_full.txt` dan `transcript_words.jsonl` masih dalam masa audio lama, jadi
selepas ~2500 s tambah lebih kurang +0.5 s, dan sahkan semula dengan audio baharu sebelum memotong.
