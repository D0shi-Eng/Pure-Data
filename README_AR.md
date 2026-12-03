<p align="center"><img src="assets/banner.png" alt="Pure-Data" width="100%"></p>

<p align="center"><a href="README.md"><img src="https://img.shields.io/badge/lang-English-2563eb"></a> <a href="README_AR.md"><img src="https://img.shields.io/badge/%D8%A7%D9%84%D9%84%D8%BA%D8%A9-%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-16a34a"></a></p>

<div dir="rtl">

# Pure-Data

Pure-Data منصة بيانات واعية بالمصدر تنزّل وتتحقق وتزيل التكرار وتعزل بيانات التقييم وتصدّر بيانات حقيقية من 189 مصدرًا رسميًا في 13 فئة: الشيفرة، هندسة البرمجيات، الوكلاء الذكيين، MCP، الأمن السيبراني، الرياضيات والعلوم.

> الحالة (من ملفات manifest بتاريخ 2026-12-03 — العمل جارٍ): تم تنزيل **36.4 GB** محليًا. التحقق ما زال قيد التشغيل.

## حالة التنزيل
| الحالة | عدد المصادر |
|---|---|
| DOWNLOADED | 139 |
| FAILED | 27 |
| PARTIAL | 13 |
| ACCESS_RESTRICTED | 6 |
| LICENSE_RESTRICTED | 2 |
| STORAGE_BLOCKED | 2 |

## المصادر حسب الفئة
| الفئة | المصادر | المنزّلة |
|---|---|---|
| 01-real-source-code | 5 | 0 |
| 02-software-engineering | 8 | 4 |
| 03-language-documentation | 40 | 32 |
| 04-clean-code-architecture | 13 | 6 |
| 05-agent-training-datasets | 8 | 6 |
| 06-agent-frameworks | 10 | 9 |
| 07-mcp-tool-calling | 15 | 14 |
| 08-complex-systems | 18 | 18 |
| 09-cybersecurity | 12 | 9 |
| 10-mathematics-logic | 12 | 8 |
| 11-ai-ml-engineering | 19 | 16 |
| 12-scientific-general-knowledge | 14 | 2 |
| 13-evaluation-benchmarks | 15 | 15 |

## البدء السريع
</div>

```bash
pip install -e .
pure-data doctor
pure-data download --source mitre-cwe
pure-data verify --source mitre-cwe
pure-data status
```

<div dir="rtl">

## قواعد الأمانة
- لا يُعلَّم أي مصدر بأنه `DOWNLOADED` دون مراجعة (revision) ودليل.
- المصادر المقيّدة أو المحجوبة أو الضخمة تبقى بحالتها الصريحة مع السبب.
- بيانات التقييم معزولة في `evaluation/` والبيانات المولّدة في `counterfactual/` فقط.

</div>
