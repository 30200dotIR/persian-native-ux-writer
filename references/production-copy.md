# Production copy: write from the screen, not the English

## Decision grid for unseen concepts
Identify the actor (person, system, administrator), actual action, object, precondition, resulting state, reversibility, audience and surface. Draft two natural Persian candidates mentally; eliminate misleading, wordy, overformal and unfamiliar choices. Prefer a familiar collocation over a rare dictionary equivalent. If both are acceptable, choose the approved project style. Never substitute terms globally without inspecting their senses. A repeated English word need not map to a single Persian word.

## State and tone contracts
- Navigation uses short noun phrases; action buttons use a concise action noun/verb phrase; instructions use polite second person. Prefer «ادامه» over «ادامه دهید» on a compact button, but use the latter in instructional prose.
- Status labels must not imply completed work when it is pending. «در صف»، «در حال پردازش»، «در انتظار تأیید»، «انجام شد»، «ناموفق»، «متوقف شد»، «لغو شد» each represent different states.
- Errors: report the known problem and an available recovery action. If unknown, say «مشکلی پیش آمد. دوباره تلاش کنید.» Never invent a cause or promise recovery. If user data might have been saved or payment might have been deducted, use verified backend state rather than a definitive success/failure claim.
- Empty state: distinguish no data, no search matches, filtered-out results, offline or insufficient permission. Do not call all of them «چیزی وجود ندارد».
- Destructive dialog: identify affected object and verified consequence. Example if permanent: title «حذف این یادداشت؟»، body «این یادداشت برای همیشه حذف می‌شود.» primary «حذف یادداشت»، secondary «انصراف». If reversible, do not claim permanence.
- Permission request: state why permission is needed for the feature; never imply it is mandatory if optional. Do not claim permission was granted before it is granted.
- Notification: make the message clear when read independently; use known object name and status. Avoid excessive exclamation marks and unsupported urgency.
- Forms: use persistent labels, actionable errors, distinguish optional vs required, preserve exact input constraints. Distinguish invalid format from unavailable username, expired code, and incorrect code.
- Marketing: benefits in natural Iranian Persian, not English idioms. Do not invent guarantees, ratings, security assurances, performance, delivery times or scarcity. Use informal spelling only when the brand explicitly adopts it; keep transactional and legal flows precise.
- Accessibility: describe action or state, not just icon shape or position. Use contextual labels for repeated controls («حذف آدرس خانه»). Avoid redundant screen-reader announcements. Test mixed directions and dynamic values.

## Translation traps at sentence level (authored examples)
| Source intent | Prefer in context | Avoid literal rendering |
|---|---|---|
| You're all set | همه‌چیز آماده است | شما همه تنظیم شده‌اید |
| Hang tight | کمی صبر کنید | محکم آویزان شوید |
| We couldn't save changes | تغییرات ذخیره نشد | ما قادر به ذخیره‌سازی تغییرات نبودیم |
| Keep me posted | از تغییرات باخبرم کنید | مرا پست‌شده نگه دارید |
| Take a look | نگاهی بیندازید / مشاهده | یک نگاه بگیرید |
| Get the most out of the app | از امکانات برنامه بهتر استفاده کنید | بیشترین را از برنامه خارج کنید |
| Pick up where you left off | ادامه از همان‌جا | جایی که ترک کردید بردارید |
| You are offline | اتصال اینترنت برقرار نیست | شما خارج از خط هستید |
| We're on it | در حال بررسی هستیم (if true) | ما روی آن هستیم |
| No results match your filters | نتیجه‌ای با این فیلترها پیدا نشد | هیچ نتیجه‌ای فیلترهای شما را مطابقت نمی‌دهد |
| Keep browsing | ادامه مرور / ادامه خرید | مرور کردن را نگه دارید |
| Something caught your eye? | چیزی پسندیدید؟ (marketing) | چیزی چشم شما را گرفت؟ |
| Turn on reminders | فعال‌کردن یادآورها | یادآوری‌ها را بچرخانید |
| Your plan is about to expire | اشتراک شما رو به پایان است | برنامه شما درباره منقضی شدن است |
| You're in control | تنظیمات در اختیار شماست (if actual feature) | شما در کنترل هستید |

## Local conventions beyond language
Do not assume locale means a particular country of residence, currency, market or calendar. For Iran-oriented products check تومان/ریال, local bank formats, Persian names, Solar Hijri date conventions, local holidays, mobile number entry and timezone from product requirements. Preserve Latin identifiers; accept/normalize Persian or Arabic digits at input only if requested and consistent with validation. Use platform locale-aware formatting, never string substitutions for monetary conversion. Test singular/plural phrases with dynamic counts; Persian counted nouns generally singular. For mixed-script labels use platform-supported bidi isolation when needed. Do not silently change code to implement preferences.

## Product-specific termbase protocol
Use the existing project glossary if present. If requested, create a small project-owned glossary with concept ID, source phrase, approved Persian, UI context, alternatives, forbidden variants, evidence URL/date, status (proposed/approved), and owner decision. No private information or raw competitor descriptions. When the user corrects a term, add its context and the correction, not an unconditional replacement rule. Reuse approved wording on future tasks. Do not modify global skill files automatically. Keep unresolved high-stakes terms for product owner review.
