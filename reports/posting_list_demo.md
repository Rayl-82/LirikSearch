# Bukti Inverted Index (Posting List)

Index: `lirik_custom_bm25`  
Jumlah dokumen: **655**  
Similarity: `{'default': {'type': 'BM25', 'b': '0.75', 'k1': '1.2'}}`

Posting list diambil langsung dari Elasticsearch (Lucene) dengan query `term` pada field `lyrics` (token sudah melalui preprocessing).

## Term `cinta` → token `cinta`

Document frequency (df): **287** dari 655 dokumen (43.8%).

Posting list (10 dokumen pertama):

| Peringkat | Doc ID | Judul | Artis |
|---:|---|---|---|
| 1 | KL-0220 | Ratu Cinta | Krisdayanti |
| 2 | KL-0511 | Cinta Itu Kamu | Geisha |
| 3 | KL-0562 | Janji Kita | Mahalini |
| 4 | KL-0488 | 1000 Malam | Rossa |
| 5 | KL-0068 | Sampai Menutup Mata | Mahalini |
| 6 | KL-0664 | Jatuh Cinta Setiap Hari | Rossa |
| 7 | KL-0552 | Izinkan Aku Mencintaimu | Repvblik |
| 8 | KL-0429 | Cintanya Aku | Tiara Andini |
| 9 | KL-0087 | Aku Sayang Padmu | Rhoma Irama |
| 10 | KL-0689 | Jangan Rubah Takdirku | Andmesh |

## Term `rindu` → token `rindu`

Document frequency (df): **84** dari 655 dokumen (12.8%).

Posting list (10 dokumen pertama):

| Peringkat | Doc ID | Judul | Artis |
|---:|---|---|---|
| 1 | KL-0234 | My Rinduku | Slank |
| 2 | KL-0048 | Kangen (Ku Akan Datang) | Dewa 19 |
| 3 | KL-0354 | Salam pada Rindu | Kunto Aji |
| 4 | KL-0404 | Kekasihku | Ayu Ting Ting |
| 5 | KL-0362 | Milik Orang | Happy Asmara |
| 6 | KL-0420 | Kering Air Mataku | Geisha |
| 7 | KL-0162 | Sampaikan Rindu | Lyodra |
| 8 | KL-0453 | Bukan Cinta Manusia Biasa | Dewa 19 |
| 9 | KL-0011 | Semalam | Armada |
| 10 | KL-0471 | Hanya Rindu | Andmesh |

## Term `hujan` → token `hujan`

Document frequency (df): **20** dari 655 dokumen (3.1%).

Posting list (10 dokumen pertama):

| Peringkat | Doc ID | Judul | Artis |
|---:|---|---|---|
| 1 | KL-0526 | Desember | Efek Rumah Kaca |
| 2 | KL-0309 | Jangan Melamun Saat Hujan | Kunto Aji |
| 3 | KL-0198 | Perjalanan Cintaku | Peterpan |
| 4 | KL-0714 | Hujan Turun | Sheila on 7 |
| 5 | KL-0162 | Sampaikan Rindu | Lyodra |
| 6 | KL-0151 | Bersama Kita Kuat | D Masiv |
| 7 | KL-0390 | Iritasi Ringan | Fourtwnty |
| 8 | KL-0289 | Di Balik Awan | Peterpan |
| 9 | KL-0366 | Genangan Hujan | Iwan Fals |
| 10 | KL-0167 | Tertawalah | Payung Teduh |

## Term `ibu` → token `ibu`

Document frequency (df): **17** dari 655 dokumen (2.6%).

Posting list (10 dokumen pertama):

| Peringkat | Doc ID | Judul | Artis |
|---:|---|---|---|
| 1 | KL-0103 | Doa Ibu | Armada |
| 2 | KL-0044 | Dadi Dunga | Nella Kharisma |
| 3 | KL-0164 | Semoga Kau Bisa Maafkanku Beribu Kali | Nadhif Basalamah |
| 4 | KL-0406 | Nglamar (Ft. Kang Herry) | Nella Kharisma |
| 5 | KL-0178 | Kandungan | Rhoma Irama |
| 6 | KL-0646 | Cinta Bukan Dusta | Noah |
| 7 | KL-0459 | Status Hamba | Wali Band |
| 8 | KL-0636 | S.o.s Cinta | Slank |
| 9 | KL-0677 | Milik Kita | Ungu |
| 10 | KL-0713 | Teteg ati | Denny Caknan |

## Catatan

- Setiap dokumen diindeks dengan `_id` yang sama pada ketiga index.
- Field `lyrics` memakai analyzer `whitespace`, sehingga token hasil preprocessing tidak dianalisis ulang oleh Lucene.
- Posting list inilah yang dipakai BM25 dan LM Dirichlet untuk menghitung skor.
