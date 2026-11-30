import json
def t(s):
    m,x=s.split(':'); return round(int(m)*60+float(x),2)
C=[
 ("01","Kilang Sama, Kak!","Chef Fikri",[
  ("54:11.83","54:19.65","HOOK: Kenapa perlu bayar lebih sedangkan anda boleh dapat kualiti yang sama dengan brand luar sana"),
  ("53:08.92","53:18.08","Apa yang kita takut kalau kena matahari... sunburn... naik jeragat"),
  ("53:29.39","53:48.84","Takut naik panau... orang lelaki tak apa, Mat Salleh suka kulit hitam"),
  ("53:59.02","54:08.18","Sebab itulah foundation ni protect, tapi nak cari susah, betul tak?"),
  ("54:20.77","54:21.73","Kak jangan terkejut"),
  ("54:35.07","54:50.79","PUNCHLINE: Kilang sama kak! Bayar sana mahal, dengan kita murah... jimatkan duit poket")]),
 ("02","Jangan Jual Murah!","Chef Fikri + host",[
  ("92:53.50","92:55.62","TEASER: Lain kali jangan jual murah"),
  ("92:34.74","92:50.16","Foundation tak melekat dekat bantal, tudung... krim malam bakteria baik"),
  ("92:50.16","92:58.12","Saya nak pesan dekat KS: lain kali jangan jual murah, jual 200"),
  ("92:58.12","93:29.60","Mat Salleh, Jepun, Korea sanggup bayar 200-300... naikkan harga 300, ini dunia punya produk"),
  ("93:29.60","93:36.18","Host: Betul tu Chef, tapi sebab live dengan Chef, kita bagi harga promosi")]),
 ("03","Demo Hujan: Tak Bercapuk","KJ + Myra",[
  ("13:09.97","13:13.23","HOOK: Ya Allah... Masya Allah (brand X lepas dilap)"),
  ("11:48.20","12:05.16","Kalau musim hujan... spray 'hujan lebat'... foundation kekal"),
  ("12:06.10","12:09.08","Ambil tisu, dab"),
  ("12:12.51","12:16.35","Foundation masih ada, tak bercapuk"),
  ("12:28.83","12:40.43","Ini kod 02, ini brand X... bukan nak burukkan mana-mana brand"),
  ("12:55.65","13:13.23","Hujan lebat (spray)... lap tisu... Ya Allah, Masya Allah"),
  ("13:50.81","13:59.09","PUNCHLINE: Lepas berhujan berpanas, kita masih intact, brand X bercapuk")]),
 ("04","Chef Cuci Muka Live","Chef Fikri",[
  ("76:02.65","76:08.01","HOOK: Ini bayar mahal ni... manager masuk"),
  ("76:36.39","76:51.09","Orang lelaki kena jaga muka... jangan cuci macam ni je, kena urut"),
  ("77:19.52","77:36.14","Masalah orang lelaki: pedih mata... tengok mata saya"),
  ("78:14.00","78:25.81","Mata tak pedih... maksudnya kemikal dia tak kuat"),
  ("79:11.23","79:24.87","PUNCHLINE: Scrub, lembut, sedap... macam buat facial kat rumah")]),
 ("05","Dari Jururawat ke Founder","KS (founder) + Chef",[
  ("60:57.72","61:01.36","HOOK: KS dulu jururawat, Chef"),
  ("61:05.92","61:07.04","13 tahun"),
  ("61:08.04","61:39.74","Nurse disuruh bersiap... idea foundation yang merawat... sebab tu Zafisha wujud"),
  ("61:48.34","62:03.70","Misi tudung putih... foundation salah melekat, kena cek tudung selalu"),
  ("62:17.42","62:29.90","PUNCHLINE: Masa terhad, solat berapa minit, jaga orang sakit... inilah teksturnya")]),
 ("06","Kelas Foundation untuk Kaum Adam","Myra + Chef",[
  ("32:52.49","32:58.05","HOOK: Kenapa orang perempuan pakai foundation? Kita buat kelas"),
  ("32:58.05","33:24.07","Confident... jaga diri sendiri -> 'Ada jin lah?' -> 'Kita tak letak jin dalam ni!'"),
  ("33:39.35","33:54.65","Chef: salutan kat muka, elak ruam, nampak sekata"),
  ("34:39.61","34:56.21","PUNCHLINE: Tak melekit dekat tudung, bantal... cium pipi suami muah-muah, tak melekat")]),
 ("07","Kuman Baik! (Sumpah Saya Pakai)","Myra + Chef",[
  ("83:57.05","84:26.77","HOOK: Lactobacillus ferment... 'Bahasa mudah dia?' 'Kuman baik!'"),
  ("84:55.35","85:12.34","Saya jujur kerja dengan Zafisha, pakai tak? Sumpah memang pakai"),
  ("85:12.34","85:26.98","PUNCHLINE: Belum 30 dah ada kedutan... 'Clash dengan boyfriend?' 'Dah kahwin!'")]),
 ("08","Jom Kira, Cikgu!","KJ + Myra",[
  ("120:56.02","121:33.08","HOOK: Jom kita kira, jadi cikgu hari ni... 18 campur 8, saya teka 17. Salah!"),
  ("121:43.42","121:59.02","Saya kirakan: 129 + 119 + 38... Ya Allah, 2-8-6"),
  ("122:17.64","122:25.18","PUNCHLINE: Terkejut ke terkejut? Ya Allah, Masya Allah")]),
 ("09","Cabaran Sumbat Beg","Myra + KJ",[
  ("123:15.30","123:18.06","HOOK: Mari kita cuba masuk!"),
  ("123:22.34","124:19.81","Serum, toner, postbiotik, foundation, sunscreen, compact, gincu... zip! Ya Allah"),
  ("124:21.39","124:25.85","PUNCHLINE: Nak balik kampung senang, bawa masuk bilik air pun boleh")]),
 ("10","Saya Bukan Dibayar","Chef Fikri",[
  ("43:31.78","43:39.32","HOOK: Saya tak mahu anda beli pasal bag, pasal muka saya kat atas"),
  ("30:33.49","30:50.61","Saya memang pakai... orang tanya kulit saya pakai apa: Zafisha cream ni sahaja"),
  ("114:00.98","114:24.06","Saya pengguna Zafisha, bukan datang saja-saja... nak share kelebihan"),
  ("114:24.06","114:36.98","PUNCHLINE: Bag ni? Saya dah tak tengok dah... ini bonus semata-mata")]),
]
out=[]
for cid,title,who,segs in C:
    S=[];tot=0
    for a,b,n in segs:
        b=b.rstrip('+'); ta,tb=t(a),t(b)
        if b=="30:54.29": tb=t("30:55.91")
        S.append(dict(src_in=ta,src_out=tb,note=n)); tot+=tb-ta
    out.append(dict(id=cid,title=title,speakers=who,duration=round(tot,1),segments=S))
    print(f"{cid} {title:35s} {tot:5.1f}s  segs={len(S)}")
json.dump(out,open('storyboard_edl.json','w'),indent=1,ensure_ascii=False)
