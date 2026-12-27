# Animation

Blender və Python ilə hazırlanmış animasiya.

## Səhnə sxemi

<!-- Sxem və ya diaqram buraya əlavə olunacaq -->

_Sxem hələ hazırlanır._

## Səhnənin təsviri

<!-- Səhnənin paraqrafı buraya əlavə olunacaq -->

_Səhnə təsviri hələ əlavə olunmayıb._

## Şəkillər

<!-- Şəkillər buraya əlavə olunacaq -->

## Skriptlər

- `scripts/animation.py` — səhnəni qurur (işıq, kamera, kub, zəmin), kubu tullanıb fırladır və kadrları PNG olaraq render edir.

### İşə salma

```bash
blender -b --python scripts/animation.py -- --frames 60 --res 720 --out renders
```

Parametrlər:
- `--frames` — kadr sayı (standart: 60)
- `--res` — kvadrat render ölçüsü, pikselllə (standart: 720)
- `--out` — çıxış qovluğu (standart: `renders`)
