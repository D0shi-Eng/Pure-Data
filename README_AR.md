<p align="center"><img src="assets/banner.png" alt="Pure-Data" width="100%" /></p>

<p align="center">
  <a href="README.md">
    <img src="https://img.shields.io/badge/Language-English-0891b2?style=for-the-badge" alt="English" />
  </a>
  <a href="README_AR.md">
    <img src="https://img.shields.io/badge/اللغة-العربية-059669?style=for-the-badge" alt="العربية" />
  </a>
</p>

<div dir="rtl">

# Pure-Data

## 1. نظرة عامة على المشروع
Pure-Data هو مستودع ومنظومة هندسية لجمع وتنظيم والتحقق من البيانات الأصلية في البرمجة وهندسة البرمجيات والذكاء الاصطناعي والوكلاء والرياضيات والعلوم والمعرفة العامة، بهدف تجهيز بيانات موثقة لتدريب النماذج اللغوية ودعم معمارية ANA-ECC والذرات المعرفية المعنونة.

## 2. رؤية المشروع
بيانات أصلية قابلة للتحقق، كل بايت فيها يعود إلى ناشره وإصداره وترخيصه، أساسًا لتدريب النماذج اللغوية وتقييمها ولبناء الذرات المعرفية المعنونة في ANA-ECC.

## 3. لماذا Pure-Data؟
- ليست فهرس روابط: المصادر تُنزَّل فعليًا وتُثبَّت إصداراتها وتُحسب بصماتها.
- حالة صادقة لكل مصدر مع السبب الحقيقي لأي تعثر.
- فصل فعلي بين بيانات التدريب والتقييم، وعزل البيانات الاصطناعية مع وسمها.

## 4. مصادر البيانات الأصلية
189 مصدرًا رسميًا؛ القائمة الكاملة بالروابط والإصدارات والتراخيص في `DATA_SOURCES.json` و`manifests/` و`reports/FINAL_REPORT.md`.

## 5. فئات البيانات
| الفئة | عدد المصادر |
|---|---|
| `01-real-source-code` | 5 |
| `02-software-engineering` | 8 |
| `03-language-documentation` | 40 |
| `04-clean-code-architecture` | 13 |
| `05-agent-training-datasets` | 8 |
| `06-agent-frameworks` | 10 |
| `07-mcp-tool-calling` | 15 |
| `08-complex-systems` | 18 |
| `09-cybersecurity` | 12 |
| `10-mathematics-logic` | 12 |
| `11-ai-ml-engineering` | 19 |
| `12-scientific-general-knowledge` | 14 |
| `13-evaluation-benchmarks` | 15 |

## 6. معمارية المستودع
`src/pure_data/` (التنزيل، التحقق، الأمان، التطبيع، الأصل، التدريب، النشر، التقارير) · `src/cli/` · `manifests/` · `staging/normalized/` (صادرات مطبّعة **غير مخصصة للتدريب**) · `training/approved/` (بيانات التدريب الوحيدة المعتمدة) · `training/quarantine/` (سجلات معرّفات المحجوب فقط) · `evaluation/` · `ana-ecc/` · `schemas/` · `reports/` · `tests/`.

## 7. خط تنزيل البيانات
git بإصدار مثبّت، Hugging Face بمراجعة مثبّتة وبصمة لكل ملف، HTTP مع الاستئناف، وواجهات ومستودعات رسمية؛ قابل للاستئناف عبر `pure-data resume`.

## 8. أصل البيانات
كل manifest يسجل الرابط والناشر والإصدار والترخيص والأحجام والأدلة والقيود، وكل سجل مُصدَّر يحمل حقل `provenance`.

## 9. التحقق من البيانات
التحقق من المخططات، كشف اللغة، إزالة التكرار التام والتقريبي، عزل بيانات التقييم، فحص الأسرار.

## 10. سلامة البيانات
SHA-256 لكل ملف، مطابقة إصدار git، أحجام وبصمات Hugging Face، فحص فك ضغط كامل، وكشف مؤشرات LFS الفارغة.

## 11. تراخيص البيانات
الأدوات بترخيص Apache-2.0، والبيانات تحتفظ بتراخيصها الأصلية (`reports/LICENSE_REPORT.md`)، ولا يُنشر إلا ما يسمح ترخيصه بذلك.

## 12. صيغ جاهزة للتدريب
المجموعات المعتمدة في `training/approved/`: `sft/` (محادثة وتعليمات) و`agent/` و`tool-calling/` و`pretraining/` و`counterfactual/` (اصطناعية، label=false) و`knowledge-atoms/`. صيغة JSONL(.gz) دائمًا وParquet للملفات حتى 50 MB. يستخدم LoRA وQLoRA بيانات SFT نفسها (الفرق في محوّل النموذج لا في البيانات). فُحصت الجاهزية بمُرمِّز حقيقي ودفعات حقيقية من محمّل بيانات دون أي تدريب: SFT PASS, LoRA PASS, QLoRA PASS, Counterfactual PASS, Tool-Calling PASS, Agent PASS, Knowledge-Atoms PASS, Continued-Pretraining PASS, ANA-ECC_v0.3 BLOCKED, ANA-ECC_v0.4 BLOCKED ([`reports/readiness.json`](reports/readiness.json)).

## 13. التوافق مع ANA-ECC
**لا نعلن التوافق مع ANA-ECC v0.3/v0.4.** لم تكن الورقتان متاحتين للجلسة التي جهّزت البيانات، لذلك لم يُنفَّذ أيٌّ من المكونات الـ21 المطلوبة (DBAM وK-DNA وKDAC وAADC والتوجيه الهرمي وحلقات التحقق وKEI …)؛ كلٌّ منها بحالة `BLOCKED_NO_SPEC` في [`ana-ecc/spec/requirements.json`](ana-ecc/spec/requirements.json) مع الحقل المقابل المحتمل في Pure-Data. خطوات رفع الحظر: [`ana-ecc/spec/README.md`](ana-ecc/spec/README.md).

## 14. بنية الذرة المعرفية
عنوان بصيغة `B<block>.C<cell>.S<stem>.A<nnnnnn>` وحقول وفق `schemas/knowledge-atom.schema.json`.

## 15. تعليمات التنزيل
</div>

```bash
pip install -e .
pure-data doctor
pure-data download --source mitre-cwe
pure-data verify --all
pure-data export --format all
pure-data approve
pure-data readiness --tokenizer path/to/tokenizer.json
pure-data publish-repo && pure-data final-report
```

<div dir="rtl">

## 16. التخزين المحلي
الطبقة 1: هذا المستودع (≤50MB في git، و50MB–2GB في Git LFS ضمن الحصة المجانية). الطبقة 2: المخزن المحلي للبيانات الخام. الطبقة 3: استضافة خارجية غير مستخدمة دون تفويض.

## 17. بيانات التقييم
معايير التقييم تُصدَّر في `evaluation/` فقط ولا تختلط بـ `training/`.

## 18. منع التلوث
فُحصت كل صادرات التدريب مقابل كل عناصر التقييم (تطابق تام، 13-gram، MinHash) ومقابل معرّفات SWE-bench Verified الـ500: 1049 إشارة اشتباه (1047 معرّفًا فريدًا)، **وكلها محجوبة** عن `training/approved/` (المراجعة: [`reports/decontamination/review.json`](reports/decontamination/review.json)). البيانات الخام لم تُمس.

## 19. الأمان والخصوصية
فحص الأسرار، استخراج آمن للأرشيفات، وعدم تشغيل أي شيفرة خارجية. انظر `SECURITY.md`.

## 20. الإحصائيات الحالية
- المصادر: **189** · المكتملة: **145** · المتحقق منها: **145**
- حجم المنزّل: **35.6 GiB**
- سجلات التدريب المعتمدة: **1445726** في `training/approved/` (المحجوب: EVAL_OVERLAP_SUSPECTED 482, EXACT_DUPLICATE_SAME_VERSION 30519, LICENSE_UNPROVEN 355)

## 21. حالة التنزيل والتحقق
| حالة التنزيل | المصادر |
|---|---|
| DOWNLOADED | 145 |
| FAILED | 20 |
| PARTIAL | 13 |
| ACCESS_RESTRICTED | 7 |
| LICENSE_RESTRICTED | 2 |
| STORAGE_BLOCKED | 2 |

| حالة التحقق | المصادر |
|---|---|
| VERIFIED | 145 |
| FAILED | 20 |
| PARTIAL | 13 |
| ACCESS_RESTRICTED | 7 |
| LICENSE_RESTRICTED | 2 |
| STORAGE_BLOCKED | 2 |

## 22. القيود
المصادر المقيدة بالرموز أو المحجوبة شبكيًا أو الأكبر من المساحة المتاحة أو غير المرخصة لإعادة التوزيع غير مكتملة، وكل حالة موثقة بسببها في `reports/FINAL_REPORT.md`.

## 23. المساهمة
انظر `CONTRIBUTING.md`.

## 24. الاستشهاد
استخدم مدخل BibTeX في `README.md`، واستشهد بالناشرين الأصليين لكل مجموعة بيانات.

## 25. ملكية المشروع
يديره [D0shi-Eng](https://github.com/D0shi-Eng)، وترخيص الأدوات Apache-2.0.

## 26. شكر للناشرين الأصليين
جميع البيانات ملك لناشريها الأصليين المذكورين في `DATA_SOURCES.json`، وPure-Data يعكسها ويتحقق منها ويعيد هيكلتها وفق تراخيصهم.

</div>
