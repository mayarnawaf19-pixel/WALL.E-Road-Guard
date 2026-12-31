# Phase 5 — مقارنة قرارات القيادة

![Replay of seed 20001](results/plots/phase5.gif)

لتشغيل العرض من المجلد الرئيسي، يعرض الأمر الأول رحلة ناجحة للنموذج
والثاني يعرض محاولة انعطاف متأخرة عند العائق الأخير.

```powershell
.\.venv\Scripts\python.exe -m evaluation.replay --seed 20001
.\.venv\Scripts\python.exe -m evaluation.replay --seed 20000
.\.venv\Scripts\python.exe -m evaluation.replay --varied --seed 20001
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## التجربة الأساسية

[الملخص](results/metrics/phase5.csv) و[الرحلات](results/metrics/phase5_trips.csv)
من evaluation.phase5. استُخدمت البذور 20000–20999 مع خمسة أخطار
في كل طريق. تتغير المسارات والأحجام والأنواع والخطورة بين الطرق. لكل بذرة
حافظنا على تلك الصفات وغيّرنا المواقع الطولية من 6،14،22،30،38
إلى مواقع بفواصل بين 4 و12. الاختيار حتمي للنموذجين، وعشوائي ببذرة ثابتة للثالث.

نسبة الاصطدام تساوي الرحلات المنتهية باصطدام مقسومة على كل الرحلات.
نسبة التجنب لكل نوع تساوي عدد الأخطار المتجاوزة من ذلك النوع مقسومًا على
مجموع المتجاوزة والمصطدم بها. لا تدخل الأخطار التي لم تصل لها السيارة في المقام.
خرج النموذج العشوائي عن الطريق 692 مرة في المجموعة العادية، لذلك لا تكفي
نسبة الاصطدام وحدها لتقييمه.

أكمل Phase 4 عدد 945 ثم 937 رحلة من ألف. وقع 91 من 118 اصطدامًا
عند الخطر الخامس. في الطريق 20000 بدأ الانعطاف من اليمين عند 37
والعائق عند 38، بينما تغيير المسار يتطلب خطوتين. هذا مثال على التأخر
ولا يفسر وحده جميع الإخفاقات.

## تجربتان منفصلتان

استخدمنا مكافآت البيئة الأصلية للتقييم في كل الحالات. كل صف من ملفات
المقارنة يمثل ألف رحلة. نقارن داخل المجموعة نفسها فقط.

- [training.phase5_trial](results/metrics/phase5_trial.csv) بالبذور 30000–30999.
  تدريب جديد 50000 خطوة مع عقوبة اصطدام إضافية 40 واستكشاف نهائي 2%.
  انخفض النجاح من 91.5% إلى 78.2% ومن 91.9% إلى 78.1%.
- [training.phase5_refine](results/metrics/phase5_refined.csv) بالبذور 40000–40999.
  تدريب إضافي 20000 خطوة بمعدل 0.0001 وذاكرة جديدة واستكشاف من 10% إلى 5%.
  انخفض النجاح من 93.7% إلى 30.4% ومن 93.3% إلى 32.1%.

احتفظنا بنموذج models/phase4.zip. تغيّر أكثر من عامل في كل تجربة واستُخدمت
بذرة تدريب واحدة لكل إعداد، فلا نعزو التراجع لعامل بعينه. لا تختبر هذه
المحاكاة أخطاء الكاميرا أو حركة العوائق أو ديناميكا السيارة الفعلية.

## Reproduction

Use a fresh working copy with the local Phase 4 ZIP and unused output paths.
Run python -m evaluation.phase5, python -m training.phase5_trial and
python -m training.phase5_refine with the project interpreter. Checkpoints
are local only. The trial scripts refuse to overwrite their checkpoints.
