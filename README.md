# Floresan Mikroskopi Görüntülerinde Klasik Görüntü İşleme ile Hücre Sayımı

**Ders:** YZM507 Sayısal Görüntü İşleme, Vize Projesi
**Öğrenci:** Kübra Girit Kopuz (244329057)

Bu projede Cell Tracking Challenge **Fluo-N2DH-GOWT1** veri setindeki ardışık floresan mikroskopi
görüntülerinde hücreler **yalnızca klasik görüntü işleme yöntemleriyle** sayılmaktadır; derin öğrenme
kullanılmamıştır. Yoğunluk dönüşümleri, uzamsal filtreler, eşikleme yöntemleri ve morfolojik işlemler
43 kontrollü deneyde karşılaştırılmış, nihai pipeline ayrı bir doğrulama kümesiyle seçilip kilitlenmiş
ve hiç görülmemiş bir sekansta test edilmiştir.

## Sonuçlar

Nihai pipeline: **Gaussian 5×5 → CLAHE (clip 4, tile 8) → k-means eşikleme (k = 3) → açma 5×5 →
kapama 5×5 → 8-bağlantılı bileşen etiketleme (min. alan 75 piksel)**

| Yöntem | Doğrulama MAE | Test MAE | Test RMSE | Bias | Zamansal tutarsızlık | Süre (ms/kare) |
|---|---|---|---|---|---|---|
| Baseline (Otsu + CCL) | 6.4 | 8.6 | 9.92 | −8.60 | 2.25 | 6.8 |
| **Nihai pipeline** | **0.8** | **2.0** | **2.31** | **−0.67** | **1.33** | 25.2 |

Nihai pipeline test hatasını baseline'a göre %77 azaltmıştır. Kalan hatanın temel kaynağı, arka plandan
ayırt edilemeyecek kadar sönük hücrelerin kaçırılmasıdır. Ayrıntılı analiz rapordadır.

## Veri seti

Veri seti boyut ve lisans nedeniyle **depoya eklenmemiştir**. Çalıştırmadan önce indirilip `data/`
klasörüne açılmalıdır:

1. https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip adresinden indirin.
2. Arşivi açın; klasör yapısı şöyle olmalıdır:

```
data/Fluo-N2DH-GOWT1/
├── 01/            t000.tif … t091.tif
├── 01_GT/TRA/     man_track000.tif … , man_track.txt
├── 02/
└── 02_GT/TRA/
```

Referans hücre sayıları TRA anotasyonlarından (her karedeki farklı hücre kimliği sayısı) elde edilir.

## Kurulum

```bash
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Notebook Git'e gönderilirken `tools/strip_images.py` filtresiyle **yalnızca görsel çıktıları** silinir;
metin çıktıları (tablolar, metrikler) GitHub'da görünür. Filtreyi kendi kopyanızda etkinleştirmek için:

```bash
git config filter.stripimg.clean "python3 tools/strip_images.py"
git config filter.stripimg.smudge cat
```

## Çalıştırma

`main.ipynb` dosyasını açın, `.venv` çekirdeğini seçin ve hücreleri **yukarıdan aşağıya sırayla**
çalıştırın. Rastgelelik içeren tek adım kare seçimidir ve sabit seed ile tekrarlanabilirdir.

| Aşama | Notebook bölümü / hücreler | Üretilen dosya |
|---|---|---|
| Kurulum, yardımcı fonksiyonlar, veri inceleme | 1–4. Kısım, Hücre 1–4b | — |
| Kare seçimi (seed = 31083) | 5. Kısım, Hücre 5–7b | `selected_frames.csv`, `reference_counts_devval.csv` |
| Baseline | 6. Kısım, Hücre 8–11 | `baseline_config.json` |
| Deneyler (E00–E42) | 7. Kısım, Hücre 12–22b | `experiments.csv` |
| Aday pipeline'lar ve doğrulama | 8. Kısım, Hücre 23–26 | `candidate_pipelines.json`, `candidate_min_area_tuning.csv`, `validation_results.csv` |
| **Kilit** (test referansları okunmadan) | 9. Kısım, Hücre 27 | `final_pipeline.json`, `test_predictions_locked.csv` |
| Test, zamansal analiz, örnekler | 9. Kısım, Hücre 28–31 | `test_results.csv`, `test_summary.csv` |
| Sonradan analiz (seçimi etkilemez) | 10. Kısım, Hücre 32 | `posthoc_candidates_test.csv` |
| Rapor Şekil 4 | 10. Kısım, Hücre 33 | `sekil4_pipeline_asamalari.png` (depoya eklenmez) |

## Deneysel tasarım

| Küme | Sekans | Kare sayısı | Kullanım |
|---|---|---|---|
| Geliştirme | 01 | 10 | Yöntem ve parametre seçimi |
| Doğrulama | 01 | 5 | Aday pipeline'lar arasında seçim |
| Test | 02 | 15 (3 blok × 5 ardışık kare) | Yalnızca son değerlendirme |

- **Seed:** öğrenci numarasının son 5 hanesi + 2026 = 29057 + 2026 = **31083**
- Geliştirme ve doğrulama kareleri arasında en az 6 kare boşluk, test blokları arasında en az 10 kare fark vardır.
- **Test kilidi:** `reference_count()` fonksiyonu Sekans 02 referanslarını `allow_test=True` verilmedikçe okumaz.
  Nihai pipeline ve test tahminleri, test referansları okunmadan önce ayrı bir commit ile kilitlenmiştir
  (`3b7a54e`, "Adım 11 KİLİT"). Sonraki commit geçmişi bu sırayı doğrular.

## Depo içeriği

```
├── main.ipynb                    Tüm kod ve açıklamalar (görsel çıktılar hariç)
├── tools/strip_images.py         Git filtresi: görsel çıktıları siler
├── requirements.txt
├── selected_frames.csv           Seçilen kareler
├── reference_counts_devval.csv   Geliştirme + doğrulama referans sayıları
├── baseline_config.json
├── experiments.csv               43 deneyin parametreleri ve metrikleri
├── candidate_pipelines.json      Doğrulamadan önce dondurulan adaylar
├── candidate_min_area_tuning.csv
├── validation_results.csv
├── final_pipeline.json           Kilitlenen nihai pipeline
├── test_predictions_locked.csv   Referanslar okunmadan kaydedilen test tahminleri
├── test_results.csv / test_summary.csv
└── posthoc_candidates_test.csv   Seçilmeyen adayların testte sonradan analizi
```

Veri seti görüntüleri ve bunlardan üretilen şekiller (`data/`, `*.png`) ile rapor dosyası `.gitignore`
ile depo dışında tutulmaktadır; notebook'taki grafikler de aynı nedenle Git'e gönderilmez
(ödev kuralı 18.5). Grafikler notebook yerel olarak çalıştırıldığında yeniden üretilir.

## Kaynak

M. Maška et al., "A benchmark for comparison of cell tracking algorithms," *Bioinformatics*, 30(11),
1609–1617, 2014. Veri seti: https://celltrackingchallenge.net/2d-datasets/
