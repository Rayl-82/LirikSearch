# Bukti Query Expansion (Sinonim)

Jumlah grup sinonim: **34** (melebihi syarat minimal 15 pasangan).

## Daftar sinonim

| No | Grup sinonim |
|---:|---|
| 1 | cinta, kasih, sayang |
| 2 | rindu, kangen, damba |
| 3 | hati, kalbu, sanubari |
| 4 | sedih, pilu, sendu, murung |
| 5 | bahagia, senang, gembira, riang |
| 6 | sahabat, kawan, teman |
| 7 | putus, pisah, berpisah |
| 8 | mimpi, angan, impian |
| 9 | bintang, gemintang |
| 10 | dunia, jagad, bumi |
| 11 | ibu, mama, emak, bunda |
| 12 | ayah, papa, bapak |
| 13 | hujan, gerimis |
| 14 | sendiri, sepi, sunyi |
| 15 | maaf, ampun |
| 16 | tuhan, gusti, allah |
| 17 | waktu, masa, zaman |
| 18 | abadi, kekal, langgeng |
| 19 | cahaya, sinar, nur |
| 20 | kembali, pulang |
| 21 | kampung, desa, dusun |
| 22 | lagu, nyanyian, tembang |
| 23 | kenangan, memori |
| 24 | harapan, asa |
| 25 | senyum, tawa |
| 26 | peluk, dekap |
| 27 | janji, ikrar |
| 28 | dusta, bohong |
| 29 | indah, cantik, elok |
| 30 | kuat, tegar, kokoh |
| 31 | bebas, lepas, merdeka |
| 32 | api, bara, nyala |
| 33 | bunga, puspa |
| 34 | wangi, harum, semerbak |

## Contoh ekspansi query (minimal 5)

### 1) `cinta yang tulus`
- **Cleaning:** `cinta yang tulus`
- **Token setelah preprocessing:** `cinta tulus`
- **Query Elasticsearch setelah ekspansi:**

```text
(cinta^1.0 OR kasih^0.7 OR sayang^0.7) (tulus^1.0)
```

| Term awal | Sinonim yang ditambahkan |
|---|---|
| `cinta` | kasih, sayang |

### 2) `rindu kepada ibu`
- **Cleaning:** `rindu kepada ibu`
- **Token setelah preprocessing:** `rindu ibu`
- **Query Elasticsearch setelah ekspansi:**

```text
(rindu^1.0 OR damba^0.7 OR kangen^0.7) (ibu^1.0 OR bunda^0.7 OR emak^0.7 OR mama^0.7)
```

| Term awal | Sinonim yang ditambahkan |
|---|---|
| `rindu` | damba, kangen |
| `ibu` | bunda, emak, mama |

### 3) `hujan di malam hari`
- **Cleaning:** `hujan di malam hari`
- **Token setelah preprocessing:** `hujan malam hari`
- **Query Elasticsearch setelah ekspansi:**

```text
(hujan^1.0 OR gerimis^0.7) (malam^1.0) (hari^1.0)
```

| Term awal | Sinonim yang ditambahkan |
|---|---|
| `hujan` | gerimis |

### 4) `patah hati karena ditinggal kekasih`
- **Cleaning:** `patah hati karena ditinggal kekasih`
- **Token setelah preprocessing:** `patah hati tinggal kasih`
- **Query Elasticsearch setelah ekspansi:**

```text
(patah^1.0) (hati^1.0 OR kalbu^0.7 OR sanubari^0.7) (tinggal^1.0) (kasih^1.0 OR cinta^0.7 OR sayang^0.7)
```

| Term awal | Sinonim yang ditambahkan |
|---|---|
| `hati` | kalbu, sanubari |
| `kasih` | cinta, sayang |

### 5) `syukur kepada Tuhan`
- **Cleaning:** `syukur kepada Tuhan`
- **Token setelah preprocessing:** `syukur tuhan`
- **Query Elasticsearch setelah ekspansi:**

```text
(syukur^1.0) (tuhan^1.0 OR allah^0.7 OR gusti^0.7)
```

| Term awal | Sinonim yang ditambahkan |
|---|---|
| `tuhan` | allah, gusti |

## Catatan

- Ekspansi memakai kamus sinonim domain lirik (`src/preprocess.py`, `SYNONYM_GROUPS`).
- Query awal diberi bobot 1.0, sinonim diberi bobot 0.7.
- Untuk mode custom, token query dan sinonim melalui preprocessing/stemming yang sama agar cocok dengan index.