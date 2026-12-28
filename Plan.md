# Plan: 4D (Zaman üzrə 3D) Dizayn — Fotoşəkil Əsaslı Səhnə

Bu sənəd təsvir olunan fotoşəkilin kompozisiyasına əsaslanan 4D səhnənin planını təsvir edir. "4D" burada 3 ölçülü fəza + zaman deməkdir: obyektlər Blender-də modelləşdirilir və zaman boyu animasiya olunur. Mövcud `scripts/animation.py` skripti bu plan üzrə genişləndiriləcək.

## 1. Məqsəd

- Fotoşəkildəki səhnənin (bina qapısı, betondan pilləkən, əsgəri forma geyimli fiqur, əlindəki papaq, daş-torpaq zəmin) sadələşdirilmiş 3D versiyasını yaratmaq.
- Zamana görə dəyişən elementlər əlavə etmək: kamera hərəkəti, işıqlandırmanın dəyişməsi, fiqurun kiçik hərəkəti (papağı qaldırıb endirmə).
- Nəticəni PNG kadrları kimi render edib video (MP4) halına gətirmək.

**Qeyd:** Fiqur real bir şəxsin dəqiq üz-cizgilərini təkrarlamayacaq. Model ümumi, stilizə olunmuş forma kimi qurulacaq və şəxsiyyəti müəyyən edən detallar (üz, ad, nişanlar) daxil edilməyəcək.

## 2. Səhnənin tərkibi

| Element | Təsvir | Blender qarşılığı |
|---|---|---|
| Zəmin | Daş-torpaq, qismən otlu | Plane + sadə material (noise tekstur) |
| Pilləkən | Betondan 2–3 pilləli, çatlı səth | Bir neçə Cube, bevel modifier |
| Qapı | Ağ çərçivəli, üst hissəsi şüşə, alt hissəsi mavi panel | Cube-lar + şüşə/mavi material |
| Divar | Açıq rəngli, yaşlı səthli betondan panel | Plane, displacement / noise |
| Fiqur | Oturmuş vəziyyətdə, kamuflyaj naxışlı geyim, qara çəkmə | Stilizə olunmuş mesh, skin/armature (opsional) |
| Papaq | Tünd yaşıl, əldə tutulub | Sadə cylinder + bevel |
| Pəncərə nişanı | Üstdə kiçik lövhə ("4 Saxlanc 1" tipli yazı) | Plane + text object (ümumi mətn) |

## 3. Kamera və kompozisiya

- Ölçü: kvadrat `--res` parametri ilə (default 720) və ya 9:16 şaquli video üçün 720×1280.
- Kamera ilk kadrda fotodakı kimi, bir az aşağıdan və mərkəzdən çəkir.
- Zamana görə: 
  - Kadr 0–30: yavaş dolly-in (kameranın fiquru yaxınlaşması).
  - Kadr 30–60: kiçik orbit (±15°) ilə fiqurun ətrafında hərəkət.
- Fokus: fiqurun gözünə deyil, ümumi kompozisiyaya (fiqur + qapı + pilləkən) yönəlir.

## 4. İşıqlandırma

- Əsas gün işığı (Sun lamp), fotodakı kimi yumşaq, yuxarıdan-soldan.
- Doldurma işığı (Area light), kölgələri yumşaldır.
- Zamana görə: işığın gücü kadr 0-dan 60-a qədər yavaş-yavaş 3.0-dan 4.5-ə qalxır (günəşin çıxmasını təqlid edir).

## 5. Animasiya mərhələləri (zaman qrafiki)

| Kadr aralığı | Hadisə |
|---|---|
| 1–15 | Səhnə göründü, kamera dolly-in başlayır |
| 16–40 | Fiqur papağı qaldırır (əl hərəkəti, sadə rotasiya) |
| 41–60 | Papaq endirilir, kamera orbit edir, işıq artır |
| 61–90 (opsional) | Sakit son kadr, toz hissəcikləri (particle system) |

## 6. Texniki addımlar

1. **Modelləşdirmə:** Səhnənin əsas həndəsi formaları (zəmin, pilləkən, qapı, divar) yaradılır.
2. **Fiqur:** Sadə, stilizə olunmuş hissələr (gövdə, qollar, ayaqlar, papaq) birləşdirilir; oturma pozası üçün fırlanma nöqtələri təyin olunur.
3. **Material:** Kamuflyaj naxışı üçün proseduru noise/voronoi əsaslı material; beton və boya üçün ayrıca materiallar.
4. **Animasiya:** `keyframe_insert` ilə papaq, kamera və işıq üçün açarlar.
5. **Render:** Mövcud skriptin render hissəsi istifadə olunur (`blender -b --python scripts/animation.py -- --frames 90 --res 720 --out renders`).
6. **Video:** PNG kadrları `ffmpeg` ilə MP4-ə çevrilir:
   ```bash
   ffmpeg -framerate 30 -i renders/frame_%04d.png -c:v libx264 -pix_fmt yuv420p out.mp4
   ```

## 7. Gələcək iş (növbə ilə)

- [ ] Səhnənin `scripts/scene_4d.py` faylında ayrıca qurulması (mövcud `animation.py` dəyişmədən qalır).
- [ ] Qapı, pilləkən və divar üçün sadə modellərin yazılması.
- [ ] Stilizə olunmuş fiqurun və papağın hazırlanması.
- [ ] Kamera və işıq açarlarının əlavə edilməsi.
- [ ] Test render (10 kadr, 360 px) və yoxlama.
- [ ] Tam render (90 kadr, 720 px) və MP4 çıxışı.
- [ ] README-nin "Scene Description" bölməsinin doldurulması.

## 8. Video paraqrafı (ssenari mətni)

> Səhnə səssiz bir günün başlanğıcı kimi açılır. Betondan pilləkənin üstündə, mavi panelli qapının yanında bir fiqur oturub. Kamera yavaş-yavaş yaxınlaşır, işıq isə yumşaq şəkildə güclənir. Fiqur əlindəki papağı bir az qaldırır, sonra yenidən aşağı salır. Kamera ətrafında dolanır və kadr boyu daş-torpaq zəminin, köhnə divarın və qapının təfərrüatları aydınlaşır. Son kadrda işıq tam yayılır, səhnə sakit bir an ərzində dayanır.

---

_Bu plan hələ icra olunmayıb. Kod və render mərhələləri növbəti addımlarda görüləcək._
