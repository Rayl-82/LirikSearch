# Contoh Preprocessing

## KL-0001 — Sederhana — Sheila on 7

**Sebelum (raw):**
```text
Tak mudah, hidup di tengah kota Jalani, hidup penuh cerita Pilihan, kadang membuat buta Terperosok ke dalam jurang Tak tahu, mana yang dibutuhkan Ataupun, sekedar diinginkan Dan kini, aku akan berjuang Keluar dari pacuan Uhhh… Tutu tuu… tutu tuu… Beruntung, aku bertemu kamu Wanita, yang menyelamatkanku Tawarkan, kebebasan pikiran Menjauh dari berlebihan Sederhana dan secukupnya Begitu kita menjalani Tapi bahagia melingkari Ada ribuan hektar taman Satu bunga yang bisa aku berikan Juga dari jutaan…
```

**Setelah cleaning:**
```text
Tak mudah, hidup di tengah kota Jalani, hidup penuh cerita Pilihan, kadang membuat buta Terperosok ke dalam jurang Tak tahu, mana yang dibutuhkan Ataupun, sekedar diinginkan Dan kini, aku akan berjuang Keluar dari pacuan Uhhh... Tutu tuu... tutu tuu... Beruntung, aku bertemu kamu Wanita, yang menyelamatkanku Tawarkan, kebebasan pikiran Menjauh dari berlebihan Sederhana dan secukupnya Begitu kita menjalani Tapi bahagia melingkari Ada ribuan hektar taman Satu bunga yang bisa aku berikan Juga dari …
```

**Setelah tokenisasi + stopword + stemming:**
```text
tidak mudah hidup tengah kota jalan hidup penuh cerita pilih kadang buat buta perosok jurang tidak tahu mana butuh dar kini aku juang keluar pacu untung aku temu kamu wanita selamat tawar bebas pikir jauh lebih sederhana cukup jalan bahagia lingkar ribu hektar taman satu bunga aku ikan juta bintang bahagia aku tunjuk sederhana bahagia bukan gaya kejar validasi semata kamu tahu kendali bahagia gar sederhana cukup jalan bahagia lingkar ribu hektar taman satu bunga aku ikan juta bintang bahagia aku…
```

## KL-0003 — Hidup Bukan Sekedar Bernapas — Iwan Fals

**Sebelum (raw):**
```text
Hidup bukan sekedar bernafas Langkahkan hidupmu dengan tegas Rentangkan sayapmu dengan bebas Mengarungi hidup tak berbatas Kita boleh saja bermimpi Asal jangan jadi pemimpi Kita boleh saja berkhayal Asal jangan jadi pengkhayal Hidup berliku-liku Kita jalani dengan teguh Hidup yang tak bertepi Kita jalani dengan pasti Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hey ya heya Hidup bukan sekedar bernafas Langkahkan hidupmu dengan tegas …
```

**Setelah cleaning:**
```text
Hidup bukan sekedar bernafas Langkahkan hidupmu dengan tegas Rentangkan sayapmu dengan bebas Mengarungi hidup tak berbatas Kita boleh saja bermimpi Asal jangan jadi pemimpi Kita boleh saja berkhayal Asal jangan jadi pengkhayal Hidup berliku-liku Kita jalani dengan teguh Hidup yang tak bertepi Kita jalani dengan pasti Hey ya heya Hidup bukan sekedar bernafas Langkahkan hidupmu dengan tegas Rentangkan sayapmu dengan bebas Mengarungi hidup tak berbatas Hidup berliku-liku Kita jalani dengan teguh Hi…
```

**Setelah tokenisasi + stopword + stemming:**
```text
hidup bukan dar nafas langkah hidup tegas rentang sayap bebas arung hidup tidak batas mimpi asal jangan jadi mimpi khayal asal jangan jadi khayal hidup liku liku jalan teguh hidup tidak tepi jalan hey heya hidup bukan dar nafas langkah hidup tegas rentang sayap bebas arung hidup tidak batas hidup liku liku jalan teguh hidup tidak tepi jalan hey heya hidup bukan dar nafas jangan sia sia hidup bukan dar nafas masa depan tang
```

## KL-0004 — Tempat Terakhir — Padi

**Sebelum (raw):**
```text
Meskipun aku di surga Mungkin aku tak bahagia Bahagiaku tak sempurna Bila itu tanpamu Lama sudah kau menemani Langkah kaki di sepanjang Perjalanan hidup penuh cerita Kau adalah bagian hidupku Dan akupun menjadi bagian Dalam hidupmu yang tak terpisah Kau bagaikan angin Di bawah sayapku Sendiri aku tak bisa seimbang Apa jadinya bila kau tak di sisi Meskipun aku di surga Mungkin aku tak bahagia Bahagiaku tak sempurna Bila itu tanpamu Aku ingin kau menjadi Bidadariku di sana Tempat terakhir melabuhk…
```

**Setelah cleaning:**
```text
Meskipun aku di surga Mungkin aku tak bahagia Bahagiaku tak sempurna Bila itu tanpamu Lama sudah kau menemani Langkah kaki di sepanjang Perjalanan hidup penuh cerita Kau adalah bagian hidupku Dan akupun menjadi bagian Dalam hidupmu yang tak terpisah Kau bagaikan angin Di bawah sayapku Sendiri aku tak bisa seimbang Apa jadinya bila kau tak di sisi Meskipun aku di surga Mungkin aku tak bahagia Bahagiaku tak sempurna Bila itu tanpamu Aku ingin kau menjadi Bidadariku di sana Tempat terakhir melabuhk…
```

**Setelah tokenisasi + stopword + stemming:**
```text
meski aku surga mungkin aku tidak bahagia bahagia tidak sempurna bila tanpa lama kamu tani langkah kaki panjang jalan hidup penuh cerita kamu hidup aku jadi hidup tidak pisah kamu bagai angin bawah sayap sendiri aku tidak imbang apa jadi bila kamu tidak sisi meski aku surga mungkin aku tidak bahagia bahagia tidak sempurna bila tanpa aku kamu jadi bidadari sana tempat akhir labuh hidup abadi bila aku hilang mungkin aku yakin kan temu
```

## KL-0005 — Utara — Selatan - Ungu

**Sebelum (raw):**
```text
Langit malam bicara sunyi Hening menyelimuti bumi Kau di sana, aku di sini Ada jarak yang tak terjembatani Ada luka yang tak terobati Berpisahlah, kita berbeda Mimpimu ke utara, aku ke selatan Tak lagi ada satu tujuan Berpisahlah meski hati tertinggal Angin berhembus bawa kabar Namun, semua terasa hambar Cinta kita seperti debu di udara Tak bisa kusentuh walau dekat Hanya bayangan terus melekat, wo Berpisahlah, kita berbeda Mimpimu ke utara, aku ke selatan Tak lagi ada satu tujuan Berpisahlah me…
```

**Setelah cleaning:**
```text
Langit malam bicara sunyi Hening menyelimuti bumi Kau di sana, aku di sini Ada jarak yang tak terjembatani Ada luka yang tak terobati Berpisahlah, kita berbeda Mimpimu ke utara, aku ke selatan Tak lagi ada satu tujuan Berpisahlah meski hati tertinggal Angin berhembus bawa kabar Namun, semua terasa hambar Cinta kita seperti debu di udara Tak bisa kusentuh walau dekat Hanya bayangan terus melekat, wo Berpisahlah, kita berbeda Mimpimu ke utara, aku ke selatan Tak lagi ada satu tujuan Berpisahlah me…
```

**Setelah tokenisasi + stopword + stemming:**
```text
langit malam bicara sunyi hening limut bumi kamu sana aku sini jarak tidak jembatan luka tidak obat pisah beda mimpi utara aku selatan tidak satu tuju pisah meski hati tinggal angin hembus bawa kabar semua asa hambar cinta debu udara tidak sentuh dekat bayang terus lekat wo pisah beda mimpi utara aku selatan tidak satu tuju pisah meski hati tinggal pisah beda mimpi utara aku selatan tidak satu tuju pisah meski hati tinggal beda mimpi utara aku selatan tidak satu tuju pisah meski hati tinggal bed…
```

## KL-0006 — Ku Tak Mungkin — Slank

**Sebelum (raw):**
```text
Banyak orang tak percaya Tentang hubungan kita Mereka slalu menduga Kita tak akan lama tapi Ku tak mungkin Berpisah... berpisah denganmu Ku tak mungkin berpisah Denganmu Pantas saja mereka Berharap kita bubar Lihat kita sering berbeda Gosip makin menyebar tapi Ku tak mungkin Berpisah... berpisah denganmu Ku tak mungkin berpisah Denganmu Sampai kapanpun akan kujaga Sampai kapanpun ku pertahankan 2 hati 1 cinta Kita slama lamanya Kita slama lamanya Ku tak mungkin Berpisah... berpisah denganmu Ku t…
```

**Setelah cleaning:**
```text
Banyak orang tak percaya Tentang hubungan kita Mereka slalu menduga Kita tak akan lama tapi Ku tak mungkin Berpisah... berpisah denganmu Ku tak mungkin berpisah Denganmu Pantas saja mereka Berharap kita bubar Lihat kita sering berbeda Gosip makin menyebar tapi Ku tak mungkin Berpisah... berpisah denganmu Ku tak mungkin berpisah Denganmu Sampai kapanpun akan kujaga Sampai kapanpun ku pertahankan 2 hati 1 cinta Kita slama lamanya Ku tak mungkin Berpisah... berpisah denganmu Ku tak mungkin berpisah…
```

**Setelah tokenisasi + stopword + stemming:**
```text
banyak orang tidak percaya hubung slalu duga tidak lama aku tidak mungkin pisah pisah aku tidak mungkin pisah pantas harap bubar lihat sering beda gosip makin sebar aku tidak mungkin pisah pisah aku tidak mungkin pisah sampai kapan jaga sampai kapan aku tahan hati cinta slama lama aku tidak mungkin pisah pisah aku tidak mungkin pisah
```
