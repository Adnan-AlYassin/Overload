# Aqwa (أقوى) — notes for Claude Code

Aqwa is a fitness app (lifting, running, sleep, cycle tracking) built by Adnan in Alexandria, Egypt.
It is a single-file web app (PWA) hosted on GitHub Pages at https://adnan-alyassin.github.io/Overload/.
The plan is to launch it on the App Store and Google Play.

## Working with Adnan

- Adnan is **not technical**. When he must do something himself (accounts, settings, Xcode, App Store Connect), give exact click-by-click steps and assume no prior knowledge.
- **Tell him what you will change before you start.** Keep it short.
- **Show screenshots of changed screens before pushing live**, then push when he says so. If he says "push", push.
- He cares a lot about looks: clean, sleek, premium. He rejects anything that looks childish, crowded or "AI-generic". Small buttons, few colours, generous spacing.
- He tests on an **iPhone (Safari)** and catches layout bugs there. Always think about iPhone Safari, not just Chrome.
- Arabic must be **Egyptian colloquial**, never formal Arabic. Example: "اعمل جديد" not "إنشاء جديد".
- Be concise. He decides fast.

## How the app is built

- Live files (repo root): `index.html`, `sw.js`, `manifest.webmanifest`, `img/`, icons. **These are generated. Do not edit them by hand.**
- Source lives in `src/`. Read `src/README.md` for build, test and release steps.
- `src/app_v9.js` holds all logic and screens:
  - `main()` renders Home into `#m`
  - `sheet()` renders full-screen pages into `#sh` based on `SH.k`
  - one delegated click handler reads `data-a` / `data-*` attributes
  - state is the object `S`, saved to localStorage key `pr1` with `save()`
- Arabic: a MutationObserver translates text nodes through `AR_DICT` (exact strings) and `AR_RX` (regex for strings with numbers) in `src/ar_dict.js`. Every new English string needs an entry. Use `translate="no"` to skip a node.
- Styles: `src/v9.css` is the newest file. Add new CSS there.
- **Every release: bump `src/ver.txt`** (the service worker cache name), so phones pick up the update. Tell Adnan to close the app fully and reopen it (twice if needed).

## iPhone Safari lessons (learned the hard way)

- Safari does not reliably lay out flex content inside `<button>`. For tiles, put an inner `<span class="ti">` that does the layout (see `.g2b.sq .ti`).
- `<input type="time">` has a large built-in minimum width. Give it `width:100%; min-width:0` inside a `minmax(0,1fr)` grid.
- Test RTL (Arabic) for every new screen: icons and arrows must sit on the correct side.

## Product decisions already made

- Home: Prime at the top, then a 2×2 grid of square tiles (Sleep | Daily 10 streak, START LIFT | START RUN, Training history | Insights), then the Muscles body map.
- Tab bar: Home | big raised red TRAIN | Me.
- Daily 10 (Arabic "عشر ثواني", formerly Journal): exactly 10 questions, one per screen. 8 yes/no habits (smart order by sleep effect), then Energy and Stress sliders (Stress always last). Tags stay in `S.jr[d]`, sliders in `S.jm[d]`. The old "Stressful day" tag is no longer asked but is kept in old data and comparisons. Only today and yesterday can be filled in.
- Treadmill runs store average incline (`inc`) and height climbed (`climb`, m). 100 m climbed counts like 1 extra km in Prime's load. Under 6.5 km/h average it is labelled Indoor walk (Incline walk at 3%+).
- Hyrox is **hidden** (`HXF=false`) until Adnan has a plan for it. Do not delete its code.
- Sleep debt: short nights add the full shortfall, long nights repay only half, and the debt fades about 20% a night.
- Cycle tracking (women only): symptom-led, small phase nudges, learns her own pattern after two cycles. Never present predictions as birth control.
- Female body map: `img/bf-*`. The 3D body view was removed for good in v24 (code, three.js and `img/3d-*`). Do not bring it back.
- GPS runs (v24): a Kalman filter (`gkFeed`) weights every reading by its accuracy and uses the GPS-reported speed when it is good; at Finish a smoother (`gkFinal`) recomputes the distance. Readings are only refused above 150 m accuracy. Gaps (phone locked, in a pocket, signal lost) are joined in a straight line and the clock keeps counting; only Pause starts a new segment. Tests: `tests/t16.py` (true-distance tracks, before vs after).
- Saved runs keep km to the metre (not 0.1 km), so pace is right.
- Workout share card (`sumCard`): lists every exercise with its own set count, wraps long names to two lines (never cuts letters), shows the top 5 by sets plus "+N more", shows Heaviest lift when there are no PRs, and uses the Prime 3D barbell. Labels follow the app language; exercise and workout names stay as typed. Tests: `tests/t17.py`.
- First launch (v25): the welcome screen shows only the AQWA logo, the barbell and GET STARTED. Then 4 intro screens (Smart targets, Prime score, Lift and run, Daily 10; list in `INS`), then setup. Only for people without a profile. A phone that never opened the app starts in the phone's language; the switch sits on the intro screens. The name screen has a quiet "Restore from backup" that goes straight to Home.
- Training history (v25): every past workout and run on the day page has a Share button that makes the same cards as after training (`dayShare`). A workout without a saved duration shows Exercises instead of Duration. Tests: `tests/t18.py`.
- Motion (v26): `sheet()` still swaps the page at once; `navRun` animates on top using a "ghost" of the old page (only transform and opacity). Pages slide (mirrored in Arabic), tabs fade, pickers and menus come up from the bottom, Lift cards grow into the page. Menus drawn inside a page (`.xmn .smn .dmm .wsp .rpk .dlg`) are lifted into a bottom sheet by `popSync`. Animations start paused and play only after Safari has painted (`navGo`), otherwise Safari skips the motion. Never set inline styles on page elements while animating (use classes): Safari rewrites the `style` text and `h1[style*=...]` rules stop matching. Tests: `tests/t19.py`. Check real motion in the iOS Simulator, not only in Playwright.
- Swipe back (v27): from the left edge (right edge in Arabic) the page follows the finger and letting go clicks the page's own Back/Close button (`BKW`, `bkBtn`). Off in Daily 10 questions, the intro, while a popup is open, and in a workout editor with unsaved changes. Tests: `tests/t20.py`.
- Plate calculator: only uses the six plates (25, 20, 15, 10, 5, 2.5 kg) and remembers which ones the user's gym has.

## Never

- Never rename the GitHub repo. The URL would change and users would lose their saved data.
- Never seed fake data into a real user's account.

## Open items for launch

- **Remind Adnan:** he needs to decide the publisher name and the support/privacy contact email, then build the privacy policy and support pages.
- Trademark check for "Aqwa" with an Egyptian lawyer (the AGWA fitness marketplace in the Gulf is a possible conflict).
- Custom domain (for example aqwa.app). Moving domains loses localStorage, so users need backup → restore.
- App Store and Google Play wrapping (likely Capacitor). Needs Xcode on Adnan's Mac, a $99/yr Apple developer account and a $25 Google Play account.
- Later: Arabic for the run share card and voice cues (the workout card is done).
- Outdated test checks (not app bugs): t2 "cannot change type of a done set", t4 "invalid backup rejected", t5 "service worker precaches body images".
