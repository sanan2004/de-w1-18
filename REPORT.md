# Həftə 1 — Hesabat (Tələbə ID: 18)

Data: `sales_18.csv` — 942 542 sətir, 40,2 MB (`wc -l` = 942 543 başlıqla).

## (a) Ən səmərəli format
| Format | MB | Yazma s | Tam oxu s | Yalnız amount s |
|---|---|---|---|---|
| CSV | 40,2 | – | 0,08 | 0,14 |
| JSON Lines | 99,1 | 5,87 | 10,33 | 7,21 |
| Parquet snappy | 7,6 | 0,53 | 0,09 | 0,01 |
| Parquet zstd | 4,7 | 0,67 | 0,09 | 0,01 |

(3 ölçmənin medianı, mənim kompüterimdə.) **Parquet zstd** ən səmərəlidir: CSV-dən 8,5×, JSONL-dən 21× kiçik; yalnız `amount` oxunuşu 0,01 s (JSONL-də 7,21 s — hər sətirdə açar adları təkrarlandığı və bütün sətir parse olunduğu üçün). JSONL CSV-dən 2,5× böyükdür, Parquet isə sütunlu saxlama + sıxışdırma ilə dəfələrlə kiçikdir. snappy yazmada bir az sürətlidir (0,53 vs 0,67 s), amma 2,9 MB daha böyükdür. Qeyd: CSV-nin tam oxunuşunun 0,08 s çıxması şübhəlidir (pandas 3 / OS keşi); bunu təkrar yoxlamaq lazımdır.

## (b) Vergüllü `store`
`Bakı, Nərimanov` dəyəri CSV-də dırnaq içində saxlanılır: `9,elektronika,"Bakı, Nərimanov",18.63,...` (235 737 sətir). `csv` modulu dırnaq içindəki vergülü ayırıcı saymır (RFC 4180), buna görə sütunlar sürüşmür.

## (c) Ədədə çevrilməyən sətirlər
2 829 sətirdə `amount` onluq vergüllə yazılıb (`"42,72"`, 0,3%) — `float()` ValueError verir. Səbəb: generator bu sətirlərdə `.` əvəzinə `,` qoyur. Emal: `replace(",", ".")` ilə çevirdim, heç bir sətir atılmadı (0 atılan). Təsir: bu sətirlərin cəmi 96 020,39 — ümumi 31 260 551,73-ün ≈0,31%-i; atılsaydı cəmi bu qədər azalacaqdı.

## Üç üsul (24 qrup, cəm 31 260 551,73 — hamısında eyni)
| Üsul | Müddət s* | tracemalloc peak | RSS |
|---|---|---|---|
| csv generator | 35,95 | 0,2 MB | 90 MB |
| pandas chunksize=100k | 8,14 | 8,3 MB | 105 MB |
| DuckDB | 0,21 | – (native) | 122 MB |

*tracemalloc yavaşladır. Qruplar arası maksimum fərq 2·10⁻⁸ — float toplama sırasından gələn yuvarlaqlaşma, əsl fərq yoxdur.

## Sınadığım məsləhətlər
(Doldurun: ən azı iki alət sınayıb nə öyrəndiyinizi bir cümlə ilə yazın — məs. `wc -l`, `ParquetFile(...).metadata`.)
