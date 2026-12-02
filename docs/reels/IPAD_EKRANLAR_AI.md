# Kavis Study — iPad screens brief (for an AI video / design tool)

> Kian için: Bu dosyayı ve `docs/screenshots/ipad-13/` içindeki 8 resmi başka bir yapay zekâya (video, reklam ya da tasarım aracına) olduğu gibi ver. Metin İngilizce, çünkü bu araçlar İngilizceyi en iyi anlıyor. Uygulamadaki Türkçe yazılar tırnak içinde aynen duruyor. En alttaki "Rules" bölümünü silme; yapay zekânın yanlış bir şey vaat etmesini önlüyor.

---

## 1. App summary

**Name:** Kavis Study
**Slogan:** "Always Improve More"
**Platforms:** iPhone and iPad app (App Store, Turkey only for now); website https://kavis.study (also used by Android users, there is no Android app).
**Audience:** university students of any field (the demo shows a pharmacy / pharmacology course).

**What it does:** The student uploads the lecturer's PDF, a photo of a slide, or a lecture recording. Kavis Study turns it into an interactive reading page **without changing the lecturer's text**. On top of the material it creates:
- a lesson summary and exam summary,
- audio narration (the page is read aloud),
- flash cards with spaced repetition,
- quizzes written in the lecturer's style (multiple choice, fill in the blank, written answer),
- a weekly study plan built around the exam date,
- progress tracking,
- an AI assistant that answers **only from the material the student uploaded** and shows the PDF page it used.

**Free trial:** 3 days, no card needed (up to 2 lessons, 60 assistant questions). After the trial the student keeps everything already made. Premium is bought inside the iPhone app; the price is shown in the App Store.

**Look and feel:** warm, calm, paper-like. Cream background `#F1E9DA`, cards `#FBF6EC`, brand burgundy `#9C2F3A`, amber accent `#F2B33D`, dark text `#2A2420`. Fonts: Poppins for the interface, Lora (a serif) for the reading text. Rounded cards, pill-shaped buttons, no emoji. Logo: an amber four-point compass star on a burgundy rounded square. The iPad layout has a narrow left sidebar with the "KAVIS STUDY" wordmark and 4 icons (lessons, plan, progress, settings) and a moon icon for dark mode at the bottom. The assistant button (burgundy circle with the amber star) is always at the top right.

**Demo data shown in the screenshots:** a fake student "Deniz", fake courses "Farmakoloji II", "Farmasötik Teknoloji", "Klinik Biyokimya", and a demo lesson "Antihipertansif İlaçlar" (antihypertensive drugs). No real person or real lecturer material.

---

## 2. The screens (files in `docs/screenshots/ipad-13/`, 2064 x 2752 each)

### 01-ana-sayfa.png — Home ("Bugün ne çalışalım?" = "What shall we study today?")
- **What you see:** greeting "Merhaba, Deniz" at top left; big title "Bugün ne çalışalım?". An amber card "Bugün tekrar günü" (today is a review day: 5 cards, 3 questions, 8 min) with buttons "Sonra" (later) and "Tekrara başla" (start review). A row of upload buttons: "PDF yükle", "Fotoğraf", "Ses kaydı", "Soru örneği". Shortcuts: "Sınav merkezi" (exam centre), "Kartlar" (cards), "Ders özeti" (summary). "Derslerim · 3 ders" (my courses) as cards with a progress bar. On the right, "Bugünün planı" (today's plan) as a checklist, and a burgundy countdown card "9 gün — Farmakoloji II · Vize · 29 Kasım" (9 days to the midterm).
- **Message:** everything for today in one place; upload anything in one tap.
- **Video idea:** start here, zoom slowly on "Bugün ne çalışalım?", then highlight the "PDF yükle" button.

### 02-okuma.png — Reading page
- **What you see:** lesson title "Antihipertansif İlaçlar" with "Farmakoloji II · Sayfa 2/8". Chapter tabs on top ("1 · Giriş", "2 · ACE inhibitörleri", "3 · Anjiyotensin reseptör blokerleri", …). Reading themes "Açık / Sepya / Koyu" (light / sepia / dark). The lecturer's text is set in a serif font in calm cards, one card per PDF page ("SAYFA 2", tags such as "Tanım" = definition, "Yan etki" = side effect, "Biliyorsun" = you know this). Key sentences are highlighted in amber. Hard words (e.g. "bradikinini", "enalapril") have a dotted underline: tap them for an explanation. Each card has a "Çevir" (translate) button. At the bottom: a floating player bar with audio narration (timer 0:14, pause button), pen, sound and card icons. At the end of the chapter: "Bölüm 2 bitti. 1 dakikada pekiştir." (chapter done, reinforce in 1 minute) with "Başla" (start).
- **Message:** same text as the lecturer's PDF, but easy and pleasant to read, with highlights, word explanations, translation and narration.
- **Video idea:** slow vertical scroll through the text, focus on the highlighted sentence, then the narration bar.

### 03-asistan.png — AI assistant
- **What you see:** the reading page in the background; a chat panel on top with the Kavis star logo and the note "Yalnızca bu dersin PDF'inden" (only from this lesson's PDF). The assistant greets: it answers only based on the "Antihipertansif İlaçlar" PDF. The student asks: "ACE inhibitörleri neden kuru öksürüğe yol açıyor?" (why do ACE inhibitors cause dry cough?). The answer explains it and ends with small source links "Antihipertansif İlaçlar · Sayfa 3", "· Sayfa 4". Input field "Bu ders hakkında sor…" with a microphone button. Small note at the bottom: the AI can make mistakes, check important info in your notes.
- **Message:** an assistant that uses only your own lesson and shows the page it came from.
- **Video idea:** type the question letter by letter, show the answer appearing, then zoom on the "Sayfa 3" source link.

### 04-ders-ozeti.png — Lesson summary ("Ders özeti")
- **What you see:** tabs "Bu ders / Genel özet / Sınav" (this lesson / general summary / exam). Left: "Zayıf olduğun konular" (your weak topics) with page numbers and "Yanlış cevap" (wrong answer) tags; a burgundy button "Bu dersin soruları" (this lesson's questions), plus "Kartlar" and "Sayfaları oku". Right: "Dokunduğun kelimeler" (words you tapped) and an amber "Tekrar için kısa özet · PDF'ten" (short summary for review, from the PDF) with bullet points, each with its page number, and "Zayıf konu" (weak topic) marks.
- **Message:** a short summary from the lecturer's own material, plus what you personally need to review.
- **Video idea:** show the summary bullets one by one with their page numbers.

### 05-test.png — Quiz ("Ders sonu sınavı" = end of lesson test)
- **What you see:** "Soru 1 / 3", tag "Çoktan seçmeli" (multiple choice). A case-style question about a 58-year-old patient with dry cough using enalapril, asking the most likely cause. Five options A–E; option B "Bradikinin birikimi" is selected (burgundy outline). Hint button "İpucu al · bu soru yarım puan sayılır" (get a hint, counts half). Big burgundy "Cevapla" (answer) button.
- **Message:** questions in the lecturer's style, made from your own material.
- **Video idea:** let the viewer guess for 2 seconds, then tap B and "Cevapla".
- **Note:** this is study content, not medical advice.

### 06-kartlar.png — Flash cards ("Kartlar")
- **What you see:** "Kartlar · Antihipertansif ilaçlar", counter "1 / 5", tag "Hocanın tarzında" (in the lecturer's style). A card in the centre: question "Beta blokerler ani kesilirse ne olur?" (what happens if beta blockers are stopped suddenly?), answer in burgundy "Geri tepki taşikardisi ve hipertansiyon görülebilir.", source "PDF · S. 6". Three buttons: "Bilmedim · 1 dk sonra" (didn't know, again in 1 min), "Zor · 10 dk sonra" (hard, 10 min), "Bildim · 4 gün sonra" (knew it, in 4 days).
- **Message:** spaced repetition: cards come back exactly when you need them.
- **Video idea:** card flip from question to answer, then tap "Bildim".

### 07-haftalik-plan.png — Weekly plan ("Ders planım")
- **What you see:** "Bu haftanın planı" (this week's plan) as a Monday–Sunday column with coloured study blocks per course (e.g. "Antihipertansif ilaçlar 25 dk", "Kart tekrarı 10 dk", "Zayıf konu sorusu: Beta blokerler 15 dk"); finished blocks are crossed out; Monday and Tuesday are "Dinlenme günü" (rest day). Right: "Bugün" (today) checklist and the burgundy "Bugünün planını başlat" (start today's plan). Buttons "Planı yeniden oluştur" (rebuild plan) and "Okul ders programım" (my school timetable). A note says the plan is prepared automatically every Sunday evening from the exam week, weak topics and review days.
- **Message:** you don't have to think about what to study when.
- **Video idea:** pan across the week, then tap "Bugünün planını başlat".

### 08-ilerleme.png — Progress ("İlerleme")
- **What you see:** stat tiles: "90 Son puan" (last score), "90 En iyi puan" (best), "27/45 Okunan sayfa" (pages read), "14 Çalışılan gün" (days studied), "5 Bugünkü kart", "14 Gün seri" (day streak). "Çalışma süresi: 4 sa 25 dk / 6 sa haftalık hedef" (study time vs weekly goal) with a bar chart per day. Exam countdown "9 gün · Vize · 29 Kasım" with "Genel özet" and "Sınav merkezi" buttons. Level "Uzman" (expert). Tip "Öneri: en verimli saatlerin 12:00–14:00 · %85" (your most productive hours). A November 2026 calendar with studied days, review days and the exam day marked in amber.
- **Message:** see your effort and how close you are to the exam.
- **Video idea:** numbers counting up, bar chart growing, end on the exam date in the calendar.

---

## 3. Suggested 30-second iPad video using these screens

1. Home (01) — "Bugün ne çalışalım?" — 3 s
2. Reading page (02) — "Same text as your lecturer. Easier to read." — 6 s
3. Assistant (03) — "Ask. Answers come only from your PDF." — 6 s
4. Summary (04) — 4 s
5. Quiz (05) — 4 s
6. Cards (06) — 3 s
7. End card: burgundy background, star logo, "Kavis Study — Always Improve More", "3 gün ücretsiz · kart gerekmez", "App Store" — 4 s

Format: vertical 9:16 (1080 x 1920). The iPad screenshots are portrait; show them inside a rounded iPad frame on the cream background, with short text above in Poppins.

---

## 4. Rules (the AI must follow these)
- Never change the app's real screens or invent features that are not in these screenshots.
- No prices or currencies. Say "3 days free, no card needed". Never say "you will be charged after the trial".
- Premium is bought only in the iPhone app; do not show a "buy" button on the website.
- The app is on the App Store in Turkey only; there is no Android app (Android users use kavis.study).
- The AI uses only the material the student uploads; the lecturer's text is never changed.
- When sharing, only quizzes, summaries and cards are shared, never the original PDF.
- No emoji, no exaggerated promises ("guaranteed pass", "better grades"), no medical claims or medical advice.
- No real student data, real names, emails or real lecturer PDFs. Only the demo data above.
