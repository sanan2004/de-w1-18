# Qərar jurnalı (ID 18)
1. **Vergüllü amount-u `replace(",", ".")` ilə düzəltdim, sətirləri atmadım.** Alternativ: ValueError-u tutub atmaq. 2 829 sətir (96 020,39 məbləğ, ümumi cəmin 0,31%-i) itəcəkdi və nəticə səhv olacaqdı.
2. **Parquet üçün zstd seçdim.** Alternativ snappy: 7,6 MB vs 4,7 MB; yazma fərqi cəmi 0,14 s, oxu eyni (0,09 s). Datam 40 MB olduğu üçün sıxışdırma xərci əhəmiyyətsizdir.
3. **pandas-da `amount`-u `dtype=str` oxuyub sonra çevirdim.** Alternativ: pandas-ın tip təxminini buraxmaq — vergüllü sətirlər sütunu `object` edərdi, `sum` səhv/yavaş olardı.
4. **Üç üsulu ayrı proseslərdə ölçdüm** ki, yaddaş ölçmələri bir-birinə təsir etməsin.
