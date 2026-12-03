# staging/normalized — NOT FOR TRAINING

Normalized exports straight from `raw/`, **before** approval. They may contain records that are
licence-unproven, suspected of evaluation overlap, secret-like or duplicated. Train only on
`training/approved/`, which `pure-data approve` builds from this folder (streaming, checkpointed,
incremental) and checks with `pure-data readiness`. Withheld record ids and reasons are in
`training/quarantine/*.ids.jsonl.gz` (ids only, no content). Raw data is never deleted.

# staging/normalized — ليست للتدريب

مخرجات مُطبَّعة قبل الاعتماد، قد تحتوي سجلات غير مثبتة الترخيص أو مشتبه بتداخلها مع التقييم أو مكررة.
التدريب فقط على `training/approved/`. معرّفات السجلات المحجوبة وأسبابها في `training/quarantine/`.
