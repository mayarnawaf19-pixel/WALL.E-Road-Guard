# Phase 4 — DQN training

Run from the project root with a fresh name to preserve the first experiment.

```powershell
.\.venv\Scripts\python.exe -m training.train --run phase4_b
```

The default run name is phase4. Each run starts from scratch using seed 42,
one CPU thread and 50,000 environment steps. Monitor records complete episodes.
The saved model supports prediction. Its ZIP excludes the replay buffer.

- Local model in models/phase4.zip and raw log in results/logs/phase4.monitor.csv
- [Benchmark counts and mean returns](results/metrics/phase4.csv)
- [Rolling training curves](results/plots/phase4.png)

## قراءة النتائج

اكتملت 2608 رحلات أثناء التدريب. يعرض الرسم متوسط آخر 100 رحلة مع الاستكشاف.
انخفض متوسط العائد من 71.30 عند الخطوة 45000 إلى 48.39 عند 50000.
حفظنا النموذج الأخير دون اختيار أفضل نقطة تدريب.

قارنا النموذج الأولي بالنموذج المحفوظ بعد إعادة تحميله على نفس الطرق
باستخدام البذور 10000 إلى 10099 والاختيار الحتمي. ارتفع عدد الرحلات
المكتملة من 7 إلى 92 من أصل 100. بقيت 7 اصطدامات بعوائق واصطدام واحد
بحفرة. هذه تجربة واحدة على طرق لها نفس تباعد الأخطار في المحاكاة.
لا تقيس النتيجة أداء سيارة حقيقية أو طرق ذات توزيع مختلف.
