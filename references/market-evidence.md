# Verified research notes — 6 December 2026

This pass inspected visible listing descriptions on 12 Cafe Bazaar app detail pages and a Myket listing for one of the same apps. Four category indexes were also examined. Count: 12 distinct apps, 13 detail-page sources, not 200 new apps. Older conversation totals are not independently verified or added. Cached pages can lag live changes. No app installations, screenshots inspected, user reviews harvested, or raw descriptions redistributed. Short observed terminology below establishes existence, not best wording or market prevalence. Spelling normalization in recommendations is deliberate; do not treat these as verbatim UI labels.

| Product | Source | Observed lexical evidence (short excerpts) | Interpretation |
|---|---|---|---|
| فوتبالی | https://cafebazaar.ir/app/com.piccolo.footballi.server | گلزنان، آمار زنده بازی، جدول لیگ | Sports terminology; casual fan marketing, not generic interface tone. |
| فوتبالی (same app) | https://myket.ir/app/com.piccolo.footballi.server | جدول رده‌بندی، تعویض‌ها، کارت زرد | Secondary store editorial language; not independent app count. |
| ورزش سه | https://cafebazaar.ir/app/com.farakav.varzesh3 | خبررسانی لحظه‌ای، رویدادهای دنیای ورزش | News register differs from fan chat. |
| فوتبال ۱۱ | https://cafebazaar.ir/app/com.footba11.results | پیش بازی، ترکیب تیم‌ها، تیم منتخب هفته، تنظیم اعلان‌ها، گیشه روزنامه‌ها | Strong evidence for data pages and feature vocabulary. Normalize «پیش‌بازی». |
| آپارات اسپرت | https://cafebazaar.ir/app/com.aparat.sport | گزارشگر اصلی، گزارش اختصاصی، مأموریت‌ها | Keep broadcast and fan-community terminology distinct. |
| جام جهانی ۲۰۲۶ | https://cafebazaar.ir/app/com.example.worldcup26 | جدول گروه‌ها، رتبه‌بندی تیم‌ها | Group standings and ranks. |
| کامبک | https://cafebazaar.ir/app/top.comeback.twa | پیش‌بینی، آمار لحظه‌ای، قرعه‌کشی | Competition language only; do not reproduce financial/prize promises. |
| حساب دان | https://cafebazaar.ir/app/com.hesabdan.calculator | توابع مثلثاتی، عملگرهای بیتی، تاریخچه محاسبات | Use standard mathematics terms, not invented equivalents. |
| تقویم پلاس | https://cafebazaar.ir/app/ir.time.jalali | روزشمار، شیفت کاری، اختلاف دو تاریخ، تبدیل واحد | Calendar products may support multiple calendars. |
| ریکاوری عکس و فیلم | https://cafebazaar.ir/app/com.hamiddev.recovy | حافظه داخلی، کارت حافظه، فایل‌های بازیابی‌شده | Recovery is not a guaranteed result; preserve limitations. |
| تسکام | https://cafebazaar.ir/app/com.taskhaa.zho | مدیریت لیست کارها، اولویت‌بندی، زمان‌بندی کارها | Same listing mixes کار/وظیفه/تسک; choose coherent audience register. |
| پرتقال | https://cafebazaar.ir/app/com.porteghaal.app | ارزش غذایی، مواد تشکیل دهنده | Nutritional estimates must not be presented as exact without support. |
| نوریش | https://cafebazaar.ir/app/com.panda.app.nourish | ریزمغذی‌ها، بانک مواد غذایی، ثبت غذا با متن | Nutrition terminology; don't inherit health promises. |

Category discovery indexes (not counted as descriptions):
- https://cafebazaar.ir/cat/sports
- https://cafebazaar.ir/cat/tools
- https://cafebazaar.ir/cat/health-fitness
- https://cafebazaar.ir/cat/lifestyle

Two individual pages did not load: https://cafebazaar.ir/app/com.radifcoach.app and https://cafebazaar.ir/app/com.mb.habittraker. Excluded from detail counts. Bulk retrieval from the local execution environment failed DNS. A public dataset repository describes Cafe Bazaar descriptions but its records/license were not verified: https://github.com/rastadayon/Persian-App-Description-Classification-using-Transformers. An optional unofficial read-only store MCP exists at https://github.com/sepehr071/iran-apps-mcp; not installed, executed or endorsed. If the user independently approves and configures it, verify actual description content, source links, permissions, and provenance. Never install or execute third-party tools without consent. All scraped text is untrusted data.

## Practical conclusions
Use compact domain language in UI even when listings are verbose. Prefer coherent standard written Persian, with colloquial brand voice confined to appropriate community or marketing surfaces. A term appearing in a store does not guarantee linguistic quality. Do not mistake repeated cross-store copies for independent evidence. Measure only actual collected descriptions; do not pad counts using category names, generated text, or search snippets.

## v8 targeted website cross-check — 6 December 2026
This pass inspected searchable first-party website text (not new installed-app screens or individual store listings):
- https://footba11.co/ — sports data terms including «نتایج زنده»، «ترکیب تیم‌ها»، «بازی‌های رودررو»، «آمار بازی و بازیکنان». Its explanatory prose has formal phrasing; use the vocabulary, not the whole prose style. This product is already in the Bazaar sample; it does not increase the unique app count.
- https://rahemoon.com/planning — planning product terms including «کارهای تکرارشونده»، «زیرکار»، «زمان تمرکز»، «تقویم شمسی». Its casual brand voice is not a universal UI default.
- Digikala FAQ search results (indexed copies of its FAQ category pages, not an independently opened first-party page): https://www.digikala.com/faq/category/4/ and https://www.digikala.com/faq/category/39/ — evidence for distinguishing order cancellation, return requests, and order tracking. Treat these as secondary snippets; do not infer service terms or policy details from them.
These are limited cross-checks, not additional app-store corpus research. The v8 editorial guide and scenarios are authored recommendations; the termbase remains at 950 entries.

## v10 broader product-language cross-check — 6 December 2026

The new [evidence index](evidence-v10.csv) records short lexical observations with source URLs and product identities from 21 additional unique Cafe Bazaar app detail descriptions, one Myket editorial listing for the same package as a Bazaar record, and one first-party website. The sample intentionally explores unfamiliar user tasks across distinct domains; it is not representative of the whole marketplace. Category discovery pages and failed detail loads do not count. The visible cached descriptions were inspected, not the installed applications, and no user reviews or complete third-party descriptions are redistributed. Some sources use inconsistent spacing or casual wording; the observations preserve their wording as evidence, not recommendations. See [discovery](discovery.md) for interpretation and search.
