# Kavis Study — backend (Supabase)

One backend for every client: web, iPhone, iPad, Mac, Android. Clients use the official Supabase SDKs
(`supabase-js` on web, `supabase-swift` on iOS/iPad/Mac, `supabase-kt` on Android later).

- **Project:** `Kavis` (`lnbfcfxxrqohcnkhlcur`, region eu-west-1, Postgres 17)
- **Schema:** `supabase/migrations/20261023152640_init.sql` (44 tables, Row Level Security on all of them) and
  `20261023152820_hardening.sql` (internal helpers moved to the `private` schema, 5 foreign-key indexes).
  **Both are applied to the Kavis project** (23 Oct 2026); the live schema was checked to be identical to the tested one.
- **Tests:** `supabase/tests/` — 40 behaviour checks (local Postgres with stubbed auth/storage:
  `psql -f 00_local_stub.sql`, both migrations, then `psql -f 10_behaviour.sql`; every line must say PASS).
  A live smoke test on Supabase (inside a rolled-back transaction) also passed.
- **Invite codes = free Premium (live since 28 Oct 2026):** migration `20261028133734_promo_codes.sql`. Tables `promo_codes` (code, days, max_uses, used, expires_at, note), `promo_redemptions` (one row per student + code), `promo_attempts` (wrong tries); RLS on, no policies, so only the service role reads them. `store_provider` gets the value `promo`. SQL `redeem_promo_code(uid, code)` (service role only) does all the checks in one transaction and writes a normal `subscriptions` row (provider `promo`, ends `now() + days`, counted from redeeming), so `is_premium`, `can_use`, `can_i`, `fair_use` need no change. Errors: `unknown`, `expired`, `used_up`, `already_redeemed`, `promo_active` (one promo at a time; a new code works after it ended), `already_premium` (a paid / manual subscription lasting at least as long wins; never downgraded or overwritten), `rate_limited` (10 wrong tries per hour per account; unknown/expired/used-up count as wrong). Edge Function `redeem-code` (`verify_jwt = true`; POST `{ code }` → `{ ok, ends_at, days }` | `{ ok: false, error, ends_at? }`, 429 when rate limited). `access_status()` now also returns `premium_until` and `premium_source` (`apple` | `promo` | …). Owner makes codes with `make_promo_codes(n, days, max_uses, expires, note)` (`supabase/scripts/make-codes.sql`, SQL Editor). AI cost: unchanged; promo users are Premium and hit the same `MONTHLY_BUDGET_USD = 3` per student (`usage_monthly`). Tests: `supabase/tests/30_promo_codes.sql` (18 checks).
- **Pre-launch security fixes (19 Nov 2026, local only until Kian says yes):** migration `20261119120000_security_hardening.sql`: RPCs `add_usage` / `add_trial_question` (atomic counters) and `claim_processing_slot` (max 2 lessons `processing` per student), all service role only; the `materials` flags trigger now locks per student and refuses a 3rd trial lesson; `promo_*` tables have no grants for the apps. Edge Functions use `_shared/budget.ts` (`overBudget`, `addUsage`, `MONTHLY_BUDGET_USD = 4`) — never read-then-write `usage_monthly`. `process-material` answers 429 `busy` when 2 lessons are already processing. `apple-purchase` accepts non-Production App Store transactions only for user ids in the secret `SANDBOX_ALLOWED_USER_IDS` (comma-separated; the App Review demo account + owner test accounts), else 403 `sandbox`. Tests: `supabase/tests/50_security_hardening.sql`, `51_trial_race.sh`, `apple-purchase/environment.test.ts`.
- **Privacy fixes (21 Nov 2026, local only until Kian says yes):** migration `20261121120000_privacy_hardening.sql`. RPC `record_consent(p_terms_version text, p_adult boolean, p_ai boolean) returns void` (signed-in student only; `p_adult=false` is refused; `p_ai=true` sets `ai_consent_at`, `false` keeps an old value) — same call for web and iPhone. `can_i('record')` = trial running or Premium (audio lessons). Storage quota in the `storage.objects` insert policy (`storage_quota_ok`). `purge_auth_audit(uid, email)` (service role) is called by the nightly purge. `apple-purchase` new action `{action:'restore', signed_transactions:[JWS…]}` (signed in) → `{premium, expires_at, status}` | 404 `{error:'no_subscription'}` | 403 `{error:'account'}` | 403 `{error:'sandbox'}`; grace period keeps Premium until `gracePeriodExpiresDate`; notifications older than the stored one are ignored. `assistant` 401 now carries `reason` (`session_not_found`, `bad_jwt`, …). `ai-health` is owner only. Tests: `supabase/tests/60_privacy_hardening.sql`, `apple-purchase/order.test.ts`, `_shared/paths.test.ts`, `_shared/report.test.ts`.
- **Shared processing of identical PDFs (LIVE since 28 Oct 2026, process-material v10):** migration `20261028120304_shared_lessons.sql` adds `materials.content_hash` (SHA-256, written only by the server; students cannot set it) and the function `copy_shared_lesson(dst)` (service role only). `process-material` hashes the stored file bytes of a new PDF lesson (never a client hash) and calls it: if another student's lesson with the same hash is `ready`, the lesson data is deep-copied with new ids (`material_content`, `material_terms`, `material_topics`, `material_chunks`, `card_decks` + `flashcards` without mistake cards and with fresh review state, the `lesson_end` quiz + `quiz_questions`, a lesson summary not tied to weak topics) and the lesson is finished like the normal path (ready + `lesson_ready` notification; the trial lesson was already counted at upload). No AI call, no AI budget. Never copied: the PDF, reading progress, term taps, highlights, notes, topic progress, quiz attempts/answers, chats, translations, shares. No link to the source (deleting it does not touch the copy). Skipped (normal AI path): different file, source not `ready`, scanned/OCR retry, or the new student's content language differs from the language the copy was written in. Tests: `supabase/tests/20_shared_lessons.sql` (12 checks; run with `10_behaviour.sql`).
- **Supabase security advisor:** the 7 remaining warnings are the RPCs the apps are meant to call
  (`access_status`, `can_i`, `content_lang_for`, `register_device`, `sign_out_device`, `study_streak`, `tap_term`);
  each one only answers about the signed-in student. That is intentional.
- **Source of truth for features:** the final design canvas "Kavis Study" + `CLAUDE.md`

## How clients talk to the backend

There are three kinds of API:

1. **Direct table access (REST through the SDK)** for the student's own data. Row Level Security makes sure a
   student only ever sees and changes their own rows, and only the columns the app is allowed to change.
2. **Database functions (RPC)** for small rules that must be the same on every device:
   `access_status`, `can_i`, `register_device`, `sign_out_device`, `content_lang_for`, `tap_term`, `study_streak`.
3. **Edge Functions** for anything that needs a secret (Claude API key, Apple keys), costs money, or must not be
   trusted to the app: processing lessons, AI generation, the assistant, payments, sharing, account deletion.

The app never writes AI output, scores, usage counters, subscriptions or shares itself — only Edge Functions
(service role) do.

## Accounts and devices

| Screen | API |
|---|---|
| Sign up / log in (email + password, Apple, Google), 6-digit email code | Supabase Auth: `signUp` with `data: { full_name, app_lang }`, `verifyOtp({ type: 'signup' })`, `signInWithIdToken` (Apple / Google) |
| Terms + KVKK checkbox | Edge `accept-terms` → `profiles.terms_version`, `terms_accepted_at` |
| After every sign-in | RPC `register_device(install_id, kind, name, app_version)` → `{ ok: true }` or `{ ok: false, devices: [...] }` → "Choose one to sign out" screen |
| Settings › My devices | `select` `user_devices` where `signed_out_at is null` |
| Sign a device out | RPC `sign_out_device(device_id)`: marks it signed out **and deletes its auth session** (`user_devices.session_id`, saved by `register_device` from the JWT's `session_id`), so it cannot refresh its login; the PostgREST pre-request check `hooks.check_session()` answers **401 `session_ended`** to any request of an ended session at once (its access token would otherwise work up to 1 h). Migration `20261027105541`. No Edge Function needed. Storage downloads are not checked by the hook (≤ 1 h). |
| Profile, "Hesap bilgilerim" | `profiles` (name, school, department, class year, photo in `avatars` bucket) |
| Settings (theme, content language, translation, reader, voice, notifications, timetable reminders, offline, plan) | `user_settings` (one row per student) |
| Push notifications | `push_tokens` (APNs now; FCM / web push later) |
| Request my data / delete account | Edge `export-data` (two files in the private bucket `exports`: `<user>/<name>.json` machine-readable copy and `<name>.html` readable report built by `_shared/report.ts` in the student's app language; emailed as 7-day signed links; Storage serves .html as text/plain, so the main button goes to the web page `/export#u=<signed link>` that shows the file in a sandboxed frame; `account_requests` kind export/done with `file_path` = the .json, the purge derives the .html name); Edge `delete-account` (`request` → `account_requests` delete/pending with `token_hash` (SHA-256) + `expires_at` 24 h and an email with the one-time link `/account/delete#t=<token>`; `confirm { token }` (no login, web page button) → SQL `confirm_account_delete` (service role only) → confirmed/`scheduled_for` +30 days; `cancel`); max 3 emails an hour per kind (429 `limit`); the app reads `account_requests` (status confirmed) for the banner; nightly pg_cron job → `delete-account` `purge` (files, then the auth user; tables by cascade; export files older than 7 days). Emails: `supabase/functions/_shared/mail.ts` (Resend API with secret `RESEND_API_KEY`; local copy: `MAILPIT_URL`, `SITE_URL`, `PUBLIC_SUPABASE_URL`) |

## Courses, term, timetable

| Screen | API |
|---|---|
| Onboarding: "Bu dönem hangi dersleri alıyorsun?" | read `course_catalog` (by department) → insert `courses` (`started_before` for "Başladı, bazılarını çalıştım") |
| Derslerim klasörü, course cards | view `course_overview` (lessons, pages, % read, minutes, next exam) |
| Course page content-language switch | `courses.content_lang_override`; RPC `content_lang_for(course_id)` |
| Exam dates, "Sınav haftanı gir" (Vize / Bütünleme) | `course_exams`, `exam_periods` |
| Okul programı (typed in) | `timetable_entries` |
| Okul programı from a photo / PDF | Edge `import-timetable` (reads the image, returns entries for the student to confirm) |

## Lessons (upload and processing)

1. App checks `can_i('upload')` (trial: 3 days, 2 lessons; Premium: always, fair use after 40/month).
2. App inserts `materials` (status `uploaded`) and uploads files to Storage `materials/<user id>/<material id>/…`,
   then `material_files` rows (one PDF, several photos, or one audio file).
3. App calls Edge `process-material`. The server:
   - reads the PDF text (OCR when the pages are scans → status `needs_ocr` first, retry does not use a trial lesson),
   - a PDF whose font has no text map (nonsense letters, e.g. "Fizyoloji" → ")L]\RORML") on ANY page (`pageGarbled` /
     `looksGarbled` in `process-material/lib.ts`) is read with OCR automatically; a page that still cannot be read
     (empty although the PDF had text there, mostly `[?]`, or still nonsense) becomes a reader block
     `{ pageFrom, pageTo, tag: 'general', unreadable: true, paragraphs: [] }` (web and iOS show "Bu sayfanın yazısı
     okunamadı…" and point to the Original PDF view); it is never sent to the AI, so it gives no terms, cards,
     questions or `material_chunks`; `material_content.stats.unreadable` counts them,
   - over 100 pages → status `too_long`; the app shows "Bölümlere ayır / Sayfa aralığı seç";
     Edge `split-material` creates child lessons (`parent_id`) of ≤ 100 pages,
   - writes `material_content.reader_doc` (the teacher's text unchanged), `material_topics`, `material_chunks`
     (for the assistant), `material_terms`, first `card_decks`/`flashcards`, a section-check `quizzes`,
   - sets status `ready` and sends a "Diyabet dersin hazır" notification.
   - Fair use: lessons with `slow_lane = true` are processed after the others.
4. Lecture recording: `materials.kind = 'audio'` with `linked_material_id` → the PDF lesson. **Speech-to-text runs on the
   device** (Apple Speech on iPhone/iPad/Mac, Android SpeechRecognizer later; the web asks for the app or uses the
   browser where supported). The app sends the timestamped transcript to Edge `process-recording`, which matches parts
   to PDF pages and finds topics the lecturer stressed (`material_topics.teacher_*`), stored in `material_content.lecture`.
   The audio file itself stays in the student's `materials` folder.

## Reading page

| Feature | API |
|---|---|
| Open a lesson | `material_content.reader_doc`, `material_terms`, `annotations`, `reading_progress` |
| `reader_doc` shape | `{ language, sections: [{ title, blocks: [{ pageFrom, pageTo, tag (definition / dose / side_effect / special / emergency), heading?, paragraphs: [segments \| { selectable, text }], molecule?, audio? }] }] }`; a segment is a string or `{ term: "<term_key>", text }` |
| `material_terms.explanation` shape | `{ "tr": { name, kind, text }, "en": { … } }` — one entry per app language |
| Translation lookup | `translations.source_hash` = SHA-256 (hex) of the sentence's UTF-8 text |
| Tap a hard word | RPC `tap_term(term_id)`; explanation in `material_terms.explanation[lang]`, missing language → Edge `explain-term` |
| Translate a sentence (literal / natural) | Edge `translate` (cached in `translations`) |
| Highlights, notes, pen | `annotations` (pen: kind `ink`, lines in `anchor.strokes`, one format for every app; the `ink` bucket only holds old iPad PencilKit files until the app turns them) |
| Page reached, "anladım", finished | `reading_progress` |
| Stopwatch | insert `study_sessions` when a session ends (also cards, quiz, review, assistant, audio) |
| Read aloud | on the device (system voice, `tts_voice`, `tts_rate`) — no server cost |

## Assistant

| Feature | API |
|---|---|
| Chat about one course or all courses | Edge `assistant` (streams). Finds the best `material_chunks` (full-text search), answers **only from them**; "Yapay zekâ + araştırma" (`source_mode = 'ai'`) may add outside knowledge and marks it `outside_pdf`. Saves `assistant_threads` / `assistant_messages` with page sources. Counts a trial question. |
| Quick actions: summarize, quiz me, explain easily, explain this page | same Edge function with an `action` |
| "Ben anlatayım" (teach-back, score /10) | `mode = 'teach_back'`, `assistant_messages.score` |
| "Soruyu çözdür" (photo of a question) | `mode = 'solve_photo'`; the photo can be added to the course's question samples |
| Offline | the app keeps the question and sends it when back online |

## Quizzes, cards, review, exam prep

| Screen | API |
|---|---|
| Section check, lesson-end exam, exam prep, combined exam | Edge `generate-quiz` (kind, course or all courses, count, weak focus, teacher style) → `quizzes` + `quiz_questions` in `content_lang_for(course)` |
| Answering | app inserts `quiz_attempts`, `quiz_answers` (choice, "Bilmiyorum", hints used, confidence); Edge `grade-quiz` sets `correct`, written-answer `ai_feedback`, score, level, updates `topic_progress.mastery`, adds confident mistakes to cards |
| Result: level, dangerous mistakes, pages to review | `quiz_attempts`, view `topic_mastery` |
| Cards (Bildim / Bilmedim) | `flashcards` (app updates the spaced-repetition columns only) |
| "Bugünün tekrarı" (summary + cards + 3 questions) | `review_sessions` (made at 04:00 local time by the job `daily-planner` for the lesson that needs it most: weak topics, topics due, lecturer's exam topics when the exam is ≤ 7 days away, due cards); `content` = `{ topics: [{ id, title, reason: weak / forgetting / lecturer }], cards, questions (≤ 3), summary }`, `minutes` 5–15; postpone / remove / done = update `status`, `scheduled_for` |
| Web `/review?id=` (Bugünün tekrarı flow) | read `review_sessions` row, the lesson's due `flashcards` (`rateCard` updates the review state), ≤3 questions of the lesson's `quiz_questions` → attempt saved + `grade-quiz`; "Bitir" = `review_sessions.status = done` |
| Web `/exam` (Sınav merkezi) | `course_exams` (read upcoming, insert / update the exam days), Edge `build-exam` (`overview`, `build`), then `/quiz?quiz=<id>` plays the built `quizzes` row and `grade-quiz` grades it |
| Ders özeti, genel özet, sınav merkezi | `summaries` (kind lesson / overall / exam_prep / weak), view `topic_mastery`, `term_lookups` (most-tapped words) |
| Soru örneklerim → "Hocanın soru tarzı" | insert `question_samples` (+ `question-samples` bucket) → Edge `analyze-style` → `teacher_styles`; switches "Sınavlarda / Kartlarda / Özetlerde" are app-editable |
| Placement test (web `/placement`, design `NewPlacement.dc.html`) | Edge `placement-test` (no AI, free; POST `{ material_id, topic_ids? }` → `{ quiz_id, count }`: max 8 of the lesson's own multiple-choice questions, max 2 per topic, copied into `quizzes` kind placement; the old placement quiz of the lesson is replaced; 404 `no questions`), played like any quiz ("Bilmiyorum" = `quiz_answers.dont_know`) |
| Placement test result (known / weak / todo) | `grade-quiz` writes `topic_progress` per topic from the test's answers only: all right = known (+5 days), some = weak (+1 day), none = todo; `build-plan` counts the pages of known topics as read |

## Study plan, progress, notifications

| Screen | API |
|---|---|
| Kendi planım (own plan) | `own_plan_items` (weekday, course, minutes; written by the app — migration `20261024140202_own_plan.sql`) |
| Ders planım (Kavis planı / kendi planım / plansız) | `user_settings.plan_mode`; Edge `build-plan` → `study_plans` + `plan_items` (stage basic → smart, `reasons`) |
| "Bugün az vaktim var", missed tasks | Edge `build-plan` with `action: 'light_day'`; missed tasks: the app moves `plan_items.day`; "Yanlışları plana ekle" = `action: 'add_mistakes'` |
| İlerleme: weekly minutes, calendar, streak, scores, weak topics, best hours | views `daily_minutes`, `topic_mastery`; RPC `study_streak()`; `quiz_attempts`; `study_sessions` by hour |
| Bildirimler | `notifications` (read, snooze). Written by the server: `daily-planner` → `review_day` or `start_now` (today's plan) at the student's `notify_time`, `class_tomorrow` (tomorrow's timetable rows with the bell on, at `class_remind_time`, when `class_remind_day_before` is on), Monday `weekly_report` (last week's minutes, days, quiz average); `process-material` → `lesson_ready`; `grade-quiz` → `exam_result` (lesson end, exam prep, combined; marked sent: no push). `data` = `{ to: '<web path>', day? }`. The job `send-notifications` pushes due rows (`sent_at` empty, or a snooze that ended) to `push_tokens` (APNs) — **switched off until the Apple APNs key is added** |

## Premium, trial, fair use

- **Trial:** `profiles.trial_started_at` + `trial_usage` (lessons, questions). `access_status()` gives everything the trial card needs.
- **Premium:** only Apple in-app purchase (StoreKit 2). The app sends the signed transaction to Edge `apple-verify`;
  Apple's server notifications go to Edge `apple-notifications`. Both write `subscriptions`. The web and every other
  device read Premium from `access_status()`. Prices are never stored — StoreKit shows Apple's local price.
- **Fair use:** `access_status().fair_use` → `{ used, limit: 40, slow, resets_on }` for the notice on the upload screen.
- **Cost limit:** every AI call adds tokens and cost to `usage_monthly`; Edge functions refuse or slow down above a per-user monthly budget.

## Sharing (Premium)

- Edge `create-share` (Premium only) → `shares` (only summary / cards / quiz, never the PDF) → link `kavis.study/s/<slug>`.
- The web page `/s/<slug>` only says "download the app" (no preview).
- In the app, Edge `open-share`: signed-in receiver gets a `share_receipts` row ("Ders gelen kutunda bekliyor");
  Premium receivers get a copy in their courses (`copied_material_id`).

## Support

`support_tickets` + `support_messages` (+ `support` bucket for screenshots). Staff answers from the server
(service role); the student gets a notification. FAQ texts stay in the apps.

## Storage buckets (all private, path starts with the student's id)

`materials` (PDF / photos / audio, 100 MB), `avatars`, `question-samples`, `ink`, `support`.

## Edge Functions

**Scheduled jobs** (live since 27 Oct 2026; pg_cron → `private.call_job(fn)` → Edge Function with header `x-cron-key` = `private.app_secrets.cron_key`, checked by RPC `check_cron_key` (service role only); the address is `private.app_secrets.functions_url`; `verify_jwt = false`; migration `20261027105541_daily_jobs_and_sessions.sql`):
- `daily-planner` (every hour at :05; works on students whose local time is 04:xx, `user_settings.time_zone`): `build-plan`'s week build (shared file `build-plan/build.ts`, plan_mode `aim` only), today's `review_sessions`, the day's notification, Monday's weekly report; each step skips what exists for today. `{ force: true, user_id?, weekday? }` runs now (tests). Rules in `jobs.ts` (19 Node tests).
- `send-notifications` (every minute, **job created inactive**): needs Supabase secrets `APNS_KEY_ID`, `APNS_TEAM_ID`, `APNS_PRIVATE_KEY` (the .p8 text), optional `APNS_BUNDLE_ID` (default `study.kavis.app`), `APNS_ENV=sandbox` for Xcode builds; without them it answers `{ off: 'no apns key' }` and changes nothing. Skips (marks sent, no push): read, push switched off, older than 2 h, signed-out device; deletes dead tokens (410 / BadDeviceToken). A failed push is not retried. Switch on: `select cron.alter_job((select jobid from cron.job where jobname = 'send-notifications'), active := true);`. JWT signing in `apns.ts` (8 Node tests).
- `purge-deleted-accounts` (03:30 UTC, see above).

**Built:** `assistant` (`verify_jwt = true`; POST `{ question, course_id?, material_id?, mode, thread_id?, lang, page_from?, page_to?, image? }` → server-sent events `{ t }` while written, then `{ done, thread_id, answer, sources, outside_pdf }` or `{ error }`; `image` = a JPEG of an exam question, solved step by step; mode `ai` adds the web search tool (max 3 searches) and returns `links`; tools `mark_weak_topic` / `add_flashcard` run in the function for the caller only (max 3 rounds) and return `acts`; with `material_id` the whole lesson text goes to the AI, prompt-cached, and it only talks about that lesson; very long lessons and course chats get the open pages + full-text search pieces), `owner-overview` (was `admin-stats`, renamed so ad blockers do not block it; `verify_jwt = true`; POST `{}` → `{ totals, users }` for the owner page `/admin`; only the owner's user id, read only), `create-share` (`verify_jwt = true`; POST `{ material_id, items }` → `{ slug }`; Premium only; items only summary / cards / quiz, never the PDF), `open-share` (`verify_jwt = true`; POST `{ slug }` → `{ premium: false }` (receipt only) | `{ premium: true, material_id, items }` (copy of the shared items as a new lesson of the receiver, once) | `{ own: true, material_id }` | 404; live v1 since 27 Oct 2026; the iPhone / iPad reader's share button calls `create-share`), `import-timetable` (`verify_jwt = true`; POST `{ file: { media_type, data } }` photo or PDF → `{ classes }`; only reads, the web adds the rows the student keeps), `group-sections` (`verify_jwt = true`; POST `{ material_id }` → `{ sections, grouped }`: a ready lesson with more than max(4, pages/8) sections gets them merged into a few general parts by the AI (only titles + pages are sent; every block stays in order), `reader_doc.grouped = true` so it runs once; the reader calls it on open), `process-material` (`verify_jwt = false`: checks the student's login itself; the next batch is called with the service key in `x-internal-key`; photos (`kind = 'photo'`, one `material_files` row per page) and scanned PDFs (`{ ocr: true }`) are read by AI text recognition first, 4 pages per run), `ai-health` (free check that the `ANTHROPIC_API_KEY` secret works: lists models, no tokens), `add-card` (`verify_jwt = true`; POST `{ term_id }` → `{ card_id, added | already }`: a flash card from a hard word's explanation, in the lesson's deck), `process-recording` (`verify_jwt = true`; POST `{ material_id, segments: [{ start, end, text }], duration }`: the transcript made in the browser → `material_content.lecture` {segments, parts (page, topic), topics (minutes, repeats, said_exam), quotes} and `material_topics.teacher_*` of the PDF), `translate` (`verify_jwt = true`; POST `{ material_id, text, target_lang, style }` → `{ text }`; a saved translation is returned free, a new one needs `can_use('generate')`), `analyze-style` (`verify_jwt = true`; POST `{ course_id }` → reads `question_samples` (+ files) → `teacher_styles` {distribution: {types, options, patterns, questions}, top_topics}), `generate-quiz` (`verify_jwt = true`; POST `{ course_id, count?, styles? }` → `quizzes` kind exam_prep + `quiz_questions` + `summaries` kind exam_prep; `types` = the question kinds the student chose: `multiple_choice` (default), `fill_blank` (text has one `____`, `model_answer` = the missing term), `written` (open question, `model_answer` = key facts); `options.types` keeps the choice), `apple-purchase` (`verify_jwt = false`: Apple's notifications have no login, 'purchase' checks the login itself; POST `{ action: 'purchase', signed_transaction }` → checks Apple's JWS (x5c chain to Apple Root CA - G3, App Store OIDs, ES256), bundle `study.kavis.app`, product, `appAccountToken` = the caller → upserts `subscriptions` (provider apple, by original transaction id; a purchase never moves to another account) → `{ premium, expires_at, status }`; POST `{ signedPayload }` = App Store Server Notifications V2 → updates status (grace, billing_retry, expired, refunded, revoked); the term plan (non-renewing) ends 5 months after purchase; `APPLE_ALLOW_XCODE=1` only in the local copy; live v1 since 27 Oct 2026), `build-exam` (`verify_jwt = true`; no AI, free; POST `{ action: 'overview' }` → `{ courses: [{ course_id, questions, types }] }` (`questions` = multiple-choice ready per course, `types` = counts per kind), `{ action: 'build', course_ids, count, weak_focus, types? }` (`types` = kinds the student wants in this exam, default multiple choice) → `quizzes` kind combined (course_id when one course) + copied `quiz_questions`; half from weak topics / earlier wrong answers when `weak_focus`; `options.sources` = question id → lesson; the iPhone "Sınav merkezi"; live v1 since 27 Oct 2026), `help-chat` (`verify_jwt = true`; Claude Haiku `claude-haiku-5-5`; POST `{ messages: [{ role, content }] (last 6 used), lang }` → `{ answer, escalate }`; the AI sees only the question, recent turns and a short PUBLIC help text inside the function; nothing is saved or logged; max 30 questions a day per user, counted in the user's auth `app_metadata` (`help_day`, `help_count`, no table) → 429 `limit`; `escalate` = the AI could not help, the web Help page `/help` then highlights the e-mail button to kavisstudy@gmail.com; live since 27 Oct 2026; limit 200 judged answers a day per student, 429 `limit`), `build-plan` (`verify_jwt = true`; POST `{ action: 'build' | 'light_day' | 'add_mistakes', today, course_id?, count? }`; rules only, no AI; the web calls `build` when the Plan page opens and the week's plan is missing or made on an earlier day), `export-data` (`verify_jwt = true`; POST `{}` → `{ sent: true }`, the file comes by email), `delete-account` (`verify_jwt = false`: request/cancel check the login themselves, `confirm` needs only the email's token; `purge` needs the `x-purge-key` from `private.app_secrets`, checked by `check_purge_key()`), `grade-quiz` (`supabase/functions/grade-quiz/`; `verify_jwt = true`; POST `{ attempt_id }` → `{ score, level, results }`; written and fill-in-the-blank answers (`quiz_questions.kind` `written` / `fill_blank` with `model_answer`; the student's text is `quiz_answers.written_answer`) are judged by `claude-haiku-5-5` (a fill-in-the-blank answer equal to the model answer ignoring case / accents needs no AI); POST `{ question_id, answer }` judges ONE typed answer right away → `{ correct, feedback }` (nothing saved; the clients call it when the student sends the answer, then the finished attempt is graded again) → `quiz_answers.correct` + `ai_feedback`, counted in the score; if the AI is unavailable they stay null; live since 27 Oct 2026).

### To build (secrets: `ANTHROPIC_API_KEY`, Apple keys)

`accept-terms`, `split-material`, `import-timetable`,
`explain-term`, `translate`, `assistant`, `generate-quiz`, `grade-quiz`, `generate-summary`, `generate-cards`,
`apple-verify`, `apple-notifications`, `create-share`, `open-share`,
- `notify-signup`: called by the trigger `profiles_notify_signup` (after insert on `profiles`, via `private.call_job` with the job key) → e-mails the owner account (ADMIN_USER_IDS first id, else the owner id) "Yeni kullanıcı" with e-mail, provider, time and total accounts (Resend; Mailpit locally). Errors never block a sign-up.

scheduled jobs: none left (`daily-planner`, `send-notifications` built — see above).

## Decisions (23 Oct 2026)

- **Region:** stays Ireland (eu-west-1). KVKK wording about EU hosting goes in the privacy notice (lawyer check).
- **Lecture recordings:** speech-to-text on the device (no server transcription cost); only the transcript goes to the AI; the sound file (up to 50 MB) is stored in the private `materials` bucket for playback.
- **Trial:** only the app's own trial (no bank card, 3 days, 2 lessons, 60 questions). No Apple free-trial offer.
  → The Paywall text "After the 3-day trial, your plan is charged to your Apple / Google Play account" must be changed.

## Still open

1. **Search for the assistant:** starts with Postgres full-text search on `material_chunks`; vector search
   (pgvector + embeddings) can be added later without changing the apps.
2. **Course catalog:** migration `20261106151035_course_catalog_fill.sql` fills `course_catalog` per department (Turkish names; live since 6 Nov 2026).
3. **Edge Functions:** none is built yet (list above). Next step after this.

## Audit fixes of 21 Nov 2026 (local only until deployed)
- `build-exam` `build` answer: `{ quiz_id, questions, requested, built, short, available, reason }`; `reason` = `not_enough_questions` when the lessons have fewer questions of the chosen types than asked.
- `process-material`: a table (rows `a | b | c`) is a block `{ pageFrom, pageTo, tag, heading?, paragraphs: [[row line]…], table: { head: string[], rows: string[][] } }`; the paragraphs keep the same row text (older readers show lines). Text before/after a table on the same page is its own block.
- `assistant`: answer language is `answerLang(question, lang)`; research mode (`mode: 'ai'`) always runs the web search (max 3) and labels outside knowledge.
- Sign in with Apple revoke: `_shared/apple-revoke.ts`. Secrets `APPLE_TEAM_ID`, `APPLE_KEY_ID`, `APPLE_CLIENT_ID` (the app's bundle id `study.kavis.app` for native sign-in), `APPLE_PRIVATE_KEY` (content of the .p8). Edge `apple-link` (`verify_jwt = true`; POST `{ authorization_code }` → `{ linked }`) saves Apple's refresh token in the user's `app_metadata.apple_refresh_token`; `delete-account` `purge` revokes it before deleting the login.
