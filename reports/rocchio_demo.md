# Bukti Rocchio Relevance Feedback

**Query awal:** `cinta yang tulus`  
**Konfigurasi:** BM25 + custom preprocessing  
**Parameter:** α = 1.0, β = 0.75, γ = 0.15

## Dokumen umpan balik

**Relevan (qrels Q01):** `KL-0136`, `KL-0220`, `KL-0665`, `KL-0294`

**Non-relevan (top-10 yang tidak relevan):** `KL-0250`, `KL-0564`, `KL-0588`, `KL-0636`, `KL-0644`

## Term query baru (positif)

| Term | Bobot |
|---|---:|
| `tulus` | 0.809002 |
| `cinta` | 0.743347 |
| `sar` | 0.097955 |
| `purnama` | 0.073635 |
| `ratu` | 0.068010 |
| `tuna` | 0.065906 |
| `mempan` | 0.061001 |
| `tell` | 0.056749 |
| `don` | 0.053736 |
| `iseng` | 0.051896 |
| `jawab` | 0.050061 |
| `nanah` | 0.049466 |
| `jodoh` | 0.046840 |
| `nyaris` | 0.046840 |
| `ho` | 0.046685 |
| `rayu` | 0.046216 |
| `main` | 0.045466 |
| `merana` | 0.044806 |
| `nilai` | 0.044806 |
| `sayat` | 0.044806 |
| `rahasia` | 0.044805 |
| `sayang` | 0.044793 |
| `kan` | 0.043018 |
| `kasih` | 0.042516 |
| `luweh` | 0.042424 |

## Term negatif (must_not)

| Term | Bobot |
|---|---:|
| `mungkin` | -0.015772 |
| `hindar` | -0.011480 |
| `lanjur` | -0.011480 |
| `takhlukan` | -0.011104 |
| `cara` | -0.010930 |

## Perbandingan hasil

### Sebelum Rocchio (BM25)

| Rank | Doc ID | Judul | Artis | Skor |
|---:|---|---|---|---:|
| 1 | KL-0136 | Tulus (Ft. Dory Harsa) | Nella Kharisma | 10.1931 |
| 2 | KL-0220 | Ratu Cinta | Krisdayanti | 6.9444 |
| 3 | KL-0250 | Mencintaimu | Mahalini | 6.4889 |
| 4 | KL-0564 | Mengapa Kita #terlanjur Mencinta | Lyodra | 6.4889 |
| 5 | KL-0588 | Cinta | Dewa 19 | 6.4889 |
| 6 | KL-0636 | S.o.s Cinta | Slank | 6.4889 |
| 7 | KL-0644 | Cinta | Geisha | 6.4889 |
| 8 | KL-0665 | Menanti Cinta | Krisdayanti | 6.4889 |
| 9 | KL-0294 | Andaikan Kau Datang | Andmesh | 6.3550 |
| 10 | KL-0110 | Bersamamu | Tulus | 6.2865 |

### Sesudah Rocchio

| Rank | Doc ID | Judul | Artis | Skor |
|---:|---|---|---|---:|
| 1 | KL-0220 | Ratu Cinta | Krisdayanti | 8.9939 |
| 2 | KL-0294 | Andaikan Kau Datang | Andmesh | 7.6848 |
| 3 | KL-0110 | Bersamamu | Tulus | 5.0522 |
| 4 | KL-0205 | Kalah Lagi | Tiara Andini | 4.9174 |
| 5 | KL-0460 | Dewiku | St 12 | 4.8934 |
| 6 | KL-0468 | Ternyata Cinta | Anji | 4.8920 |
| 7 | KL-0649 | Cinta Luar Biasa | Andmesh | 4.5996 |
| 8 | KL-0419 | Jalani Sepenuh Hati | D Masiv | 4.5058 |
| 9 | KL-0087 | Aku Sayang Padmu | Rhoma Irama | 4.4639 |
| 10 | KL-0665 | Menanti Cinta | Krisdayanti | 4.4380 |
