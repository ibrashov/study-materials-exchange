# Week 14: AI Material Validator V3 — PDF Content Analysis and Course-Title Relevance

V3 adds local, bounded PDF text extraction and lightweight course and title classifiers before the existing storage operation. Successful uploads use the existing Material and XP transaction. The default is OFF. Shadow mode records decision codes and timings. Enforce mode can block only configured semantic mismatch categories and permits abstentions and V3 failures.

The research corpus contains 28 project-authored passages and 72 held-out title pairs. Course macro F1 was 1.000 and title macro F1 was 0.979 on this small held-out split. At the operational thresholds, all 24 evaluated course pairs abstained. The exported model is 204,327 bytes. Local Windows V3 p95 was approximately one second on the 100-page generated PDF. All 139 backend tests passed after project-local PostgreSQL was started, including an HTTP test for storage, database and XP behavior in SHADOW and ENFORCE. Linux resource use and Render deployment remain unverified.

Rollback by setting `MATERIAL_VALIDATOR_V3_ENABLED=false` and restarting the application. The integration requires no schema migration or new production package. The Windows worker has a timeout and per-app-process concurrency limit, while the hard address-space limit applies on Linux. The existing structural PDF parser remains in the backend.

Suggested commit message

```text
feat(ml): add lightweight PDF content validation and document relevance classification
```
