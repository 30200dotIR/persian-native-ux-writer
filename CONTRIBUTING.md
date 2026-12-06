# Contributing / مشارکت در پروژه

Contributions are welcome from Persian-speaking users, UX writers, translators and developers. The most useful contribution is a small, reproducible language problem with enough product context to make a sound decision.

## Report unnatural Persian

Use the repository's [issue tracker](https://github.com/30200dotIR/persian-native-ux-writer/issues). Include the intended action or state, existing wording, your proposed natural Persian, why it is better, and a redacted screenshot or short example when available. Specify tone and audience. A valid translation in one context is not automatically wrong everywhere.

## Submit market evidence

Use the schema in [evidence-v10.csv](references/evidence-v10.csv) and follow [the discovery protocol](references/discovery.md). Include a verified public source URL, stable product ID, exact short excerpt, inspection date, channel and interpretation. Do not copy full app descriptions or user reviews. Do not submit confidential client strings, personal data or third-party materials you cannot share. Use the same product ID across stores; do not count duplicates as independent apps.

## Submit a change

1. Discuss large linguistic, architecture or compatibility changes before implementing them.
2. Keep the skill universal; add optional specialized guidance only when necessary. Use natural Persian and preserve existing engineering behavior.
3. For scripts, add focused regression tests and keep Python standard-library compatibility (3.10+).
4. Run `python -m unittest discover -s tests -v` and `python scripts/evidence.py --limit 1` from the repository root.
5. Open a pull request describing the evidence, the rationale and tests actually performed. A model's opinion or automated test is not a human native-speaker review.

The repository does not yet have a declared open-source license. Do not assume third-party redistribution rights; the maintainer must choose the license before accepting contributions under an open-source licensing policy.

<div dir="rtl" align="right">

### برای پیشنهاد اصلاح متن فارسی

معنی و کاربرد واقعی متن را بنویسید، عبارت فعلی و پیشنهادتان را کنار هم بیاورید و دلیل انتخابتان را توضیح دهید. اگر از یک محصول ایرانی مثال می‌آورید، نشانی عمومی و بخش مربوط را ذکر کنید. هدف، فارسی طبیعی و دقیق است، نه جایگزینی مکانیکی واژه‌ها.

</div>
