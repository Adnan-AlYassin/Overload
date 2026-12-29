# STRENZ (سترينز) — notes for Claude Code

STRENZ is a fitness app (lifting, running, sleep, cycle tracking) built by Adnan in Alexandria, Egypt.
It is a single-file web app (PWA) hosted on GitHub Pages at https://adnan-alyassin.github.io/Overload/.
The plan is to launch it on the App Store and Google Play.
It was called **Aqwa (أقوى)** until v28 and **ORSO** in v28 and v29. The folder, the GitHub repo (`Overload`) and some internal code names still use old names. That is fine: users never see them.

## Brand (v30)

- Name: **STRENZ** in English, always capitals. **سترينز** inside Arabic sentences. The logo stays in English in both languages. Adnan's decision is final; do not suggest other names.
- Guide and all assets: `brand/` (open `brand/index.html`). Never edit those files by hand. They come from `src/art/strenz.py` (logo, icons, splash) and `src/art/strenz_kit.py` (store pictures, social, guide; it takes its own app pictures, so run `build.py` first and run it again when screens change).
- Logo: slanted, straight-cut letters, only the Z is red, torn into three slashes. Every letter has a soft fade with light from the top right: red `#ff6a5a` → `#e5383b` → `#96191e`, white `#ffffff` → `#f3f4f6` → `#b4bac5`. The numbers live in `src/art/strenz.py` (`FADE`) and `src/app_v9.js` (`LGF`); keep them the same. One-colour versions and the small icon stay flat. The icon is the torn red Z. Under 50 px use the small version (wider cuts).
- Welcome screen (v30): contour lines (`WLT`) and a red diagonal stripe behind the logo and barbell (`welBg`). Adnan loves this background.
- **Never** draw a mascot or animal. Never type the logo in a font.
- Colours: Night `#0e0f12`, Card `#17191e`, Raised `#22252c`, Line `#323640`, Chalk `#f3f4f6`, Steel `#8a909c`, STRENZ Red `#e5383b`. Plate colours are for data only.
- Light mode (v31): ivory, **colours only**, on every screen. Ivory `#f4efe6`, Card `#fffcf6`, Raised `#f0e9dc`, Line `#e6dfd2`, Ink `#17191e`. START RUN and other run buttons are near-black in light, blue in dark. It follows the phone (`S.thm` empty or `auto`), or Light / Dark chosen in Me > Appearance. Approved mockups: `~/Downloads/STRENZ/7 Final`.
- The lift screen, the Sleep and Daily 10 tiles and the bottom bar (Home | big red TRAIN | Me) must keep their layout exactly. Adnan rejected a big-circle lift screen, a changed Daily 10 card and a four-tab bar.
- Taglines (Adnan has not picked one yet): "Quietly strong." / "قوي من غير دوشة.", "Strength, every day." / "كل يوم أقوى.", "Built heavy." / "اتبني على التقيل."
- "وترجع أقوى" in `ar_dict.js` means "come back stronger". It is not the old name. Leave it.
- Backups made as Overload, Aqwa or ORSO must always restore (`app` is `overload`, `aqwa`, `orso` or `strenz`). Tests: `tests/t21.py`.
- On iPhone, a Home Screen icon keeps the name and picture it was added with. **Deleting that icon deletes its data.** Users must back up first, then re-add and restore, or just keep the old icon.

## Working with Adnan

- Adnan is **not technical**. When he must do something himself (accounts, settings, Xcode, App Store Connect), give exact click-by-click steps and assume no prior knowledge.
- **Tell him what you will change before you start.** Keep it short.
- **Show screenshots of changed screens before pushing live**, then push when he says so. If he says "push", push.
- He cares a lot about looks: clean, sleek, premium. He rejects anything that looks childish, crowded or "AI-generic". Small buttons, few colours, generous spacing.
- He tests on an **iPhone (Safari)** and catches layout bugs there. Always think about iPhone Safari, not just Chrome.
- Arabic must be **Egyptian colloquial**, never formal Arabic. Example: "اعمل جديد" not "إنشاء جديد".
- Be concise. He decides fast.

## How the app is built

- Live files (repo root): `index.html`, `sw.js`, `manifest.webmanifest`, `img/`, icons (from `brand/icons/web`). **These are generated. Do not edit them by hand.**
- Source lives in `src/`. Read `src/README.md` for build, test and release steps.
- `src/app_v9.js` holds all logic and screens:
  - `main()` renders Home into `#m`
  - `sheet()` renders full-screen pages into `#sh` based on `SH.k`
  - one delegated click handler reads `data-a` / `data-*` attributes
  - state is the object `S`, saved to localStorage key `pr1` with `save()`
- Arabic: a MutationObserver translates text nodes through `AR_DICT` (exact strings) and `AR_RX` (regex for strings with numbers) in `src/ar_dict.js`. Every new English string needs an entry. Use `translate="no"` to skip a node.
- Styles: `src/light.css` is the newest file (v31 screens and light mode); `src/v9.css` is before it.
- Light mode colours: `src/light.py` runs in the build. It swaps every fixed colour in the older CSS files for a named one with a dark and a light value, so dark stays exactly as written. A new fixed colour needs an entry in its table `M` (or use `var(--ink)` and friends). In `app_v9.js` use `LTM()` for light, and `CC()` for canvas colours. `tests/t24.py` measures the contrast of all words on 34 screens in light.
- **Every release: bump `src/ver.txt`** (the service worker cache name), so phones pick up the update. Tell Adnan to close the app fully and reopen it (twice if needed).

## iPhone Safari lessons (learned the hard way)

- Safari does not reliably lay out flex content inside `<button>`. For tiles, put an inner `<span class="ti">` that does the layout (see `.g2b.sq .ti`).
- `<input type="time">` has a large built-in minimum width. Give it `width:100%; min-width:0` inside a `minmax(0,1fr)` grid.
- Test RTL (Arabic) for every new screen: icons and arrows must sit on the correct side.

## Product decisions already made

- Home (v31): date, Prime score inside the barbell with one line under it (no card, no Sleep/Load numbers: those are in Insights), square tiles Sleep | Daily 10, wide START LIFT and START RUN buttons (`wideBtn`), square tiles Training history | Insights, then the Muscles body map.
- Muscles page (v31, `bodyPage`): big body map, Fresh to Sore scale, all muscles sorest first (tap one for details), then Sets per muscle this week. Sleep page (v31, `slpHtml`): purple ring, Sleep debt, last 7 nights, consistency, goal. Both use `pgHead` (back, name, info).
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
- First launch (v25): the welcome screen shows only the STRENZ logo, the barbell and GET STARTED. Then 4 intro screens (Smart targets, Prime score, Lift and run, Daily 10; list in `INS`), then setup. Only for people without a profile. A phone that never opened the app starts in the phone's language; the switch sits on the intro screens. The name screen has a quiet "Restore from backup" that goes straight to Home.
- Training history (v25): every past workout and run on the day page has a Share button that makes the same cards as after training (`dayShare`). A workout without a saved duration shows Exercises instead of Duration. Tests: `tests/t18.py`.
- Motion (v26): `sheet()` still swaps the page at once; `navRun` animates on top using a "ghost" of the old page (only transform and opacity). Pages slide (mirrored in Arabic), tabs fade, pickers and menus come up from the bottom, Lift cards grow into the page. Menus drawn inside a page (`.xmn .smn .dmm .wsp .rpk .dlg`) are lifted into a bottom sheet by `popSync`. Animations start paused and play only after Safari has painted (`navGo`), otherwise Safari skips the motion. Never set inline styles on page elements while animating (use classes): Safari rewrites the `style` text and `h1[style*=...]` rules stop matching. Tests: `tests/t19.py`. Check real motion in the iOS Simulator, not only in Playwright.
- Swipe back (v27): from the left edge (right edge in Arabic) the page follows the finger and letting go clicks the page's own Back/Close button (`BKW`, `bkBtn`). Off in Daily 10 questions, the intro, while a popup is open, and in a workout editor with unsaved changes. Tests: `tests/t20.py`.
- Soreness from runs and walks (v29): `runHit` gives each run points on the lift scale (one hard set = 20) with the same 40 h fade. Flat distance and pace, climb (glutes, hamstrings, calves), descent (quads) and how much the person has run in the last 6 weeks (`rFam`, 1.4 down to 0.6). Outdoor climb and descent are saved from GPS height as `up`/`dn`. Research basis: ACSM energy equations; Franz and Kram 2012. The muscle split and the history factor are our own estimates. Tests: `tests/t22.py`.
- Prime (v29): Body (HRV, resting heart rate) is hidden until a health tracker is connected (`S.trk`, read by `HLTH()`). Without it Prime = Sleep 55% + Load 45%; with it 40/30/30. Do not delete the Body code.
- Prime line (v29): `pLine` changes once the user has trained today (a finished lift, or a run or walk worth about 1 km of running).
- Live bar (v29): a run, walk, treadmill or lift keeps going while browsing; `lvUi` draws the bar (`#lvb`). Only one run at a time. It still cannot track with the phone locked or in another app on the website.
- Home header (v29): only the date, no greeting. Arabic weekdays are colloquial (`ARWD`).
- Plate calculator: only uses the six plates (25, 20, 15, 10, 5, 2.5 kg) and remembers which ones the user's gym has.

## iPhone app (Capacitor, branch `ios-app` until merged)

- Lives in `ios-app/` (Capacitor 9, Swift Package Manager, no CocoaPods). `webDir` is `../src/site`, the same build output as the website, so `src/` stays the single source. The live site is never touched by an iPhone build.
- Build: `cd ios-app && npm run build` (runs `src/build.py`, then `npx cap sync ios`), then
  `cd ios/App && xcodebuild -project App.xcodeproj -scheme App -configuration Debug -sdk iphonesimulator -destination 'id=<sim>' -derivedDataPath ../DerivedData -quiet build`.
  xcodebuild must run **outside the sandbox** (actool fails with "AssetCatalogSimulatorAgent" otherwise). Do not open the Xcode GUI: the Mac is a 2019 Intel MacBook Pro with 8 GB RAM. Use one simulator (iPhone 17 Pro, runtime iOS 26.3). If it stops redrawing, memory is full: shut it down and boot again.
- Native files: `ios/App/App/AqwaLivePlugin.swift` (plugin `AqwaLive`: start/update/end/available, registered in `AqwaBridgeViewController`), `ios/App/Shared/AqwaWorkoutAttributes.swift` (shared by app and widget), `ios/App/AqwaLiveActivity/` (widget extension: Lock Screen + Dynamic Island, bundle id `app.strenz.ios.LiveActivity`), `ios/App/App/rest_done.caf` (the rest chime as a notification sound). The pbxproj was edited by script; keep target and file lists in sync if you add files.
- Web side (`src/app_v9.js`): `NAT()` is true only inside the app. `laState()` builds the Live Activity state, `laSync()` starts/updates/ends it, `lnSync()` schedules the "Rest over" local notification (id 7001, plays `rest_done.caf`, vibrates when locked; skipped when ORSO sound is off). In a browser all of this does nothing. The service worker is not registered inside the app.
- Daily 10 reminder (iPhone app only, Adnan chose option A and text 1): `drPlan` schedules the next 7 evenings on the phone (ids 7100 to 7107, default 21:00, saved in `S.d10r`), only days not filled in; saving Daily 10 cancels tonight's. Setting in Me. iOS is asked for permission after a Daily 10 is saved. A tap that opens a fully closed app arrives before Capacitor listens, so `AppDelegate.launchTap` keeps it and `AqwaLive.launchTap()` hands it over. The website cannot do this without a push server. Tests: `tests/t23.py`.
- Live Activity texts follow the app language; exercise and workout names stay as typed (wrapped with `bi()` so mixed Arabic/English reads right).
- Known limit: after rest ends while locked, the countdown sits at 0:00 until iOS refreshes it; the notification announces "Go".
- The iPhone app has its **own storage**, separate from the Safari PWA. Users move data with Backup → Restore.
- Splash screen: `LaunchScreen.storyboard` centres a small logo (`Splash.imageset`, from `brand/icons/ios/splash-logo@*`) on the dark background. Do not use a full-screen 2732 px picture: iOS shows it as plain black.
- Bundle id `app.strenz.ios`, display name STRENZ. Swift files, the widget target and the `AqwaLive` plugin keep their old internal names on purpose.

## Later: TestFlight and the App Store

- Apple Developer Program ($99/yr) in the publisher's name. Then App IDs for `app.strenz.ios` and `app.strenz.ios.LiveActivity` (same team), signing certificates and provisioning profiles (let Xcode Cloud / automatic signing manage them).
- Adnan's iPhone runs iOS 27.2, newer than Xcode 26.3 supports, so real-device testing goes through **cloud builds + TestFlight**: Xcode Cloud (25 free hours a month with the membership) or GitHub Actions macOS runners.
- **April 2027:** Apple will require apps to be built with the iOS 27 SDK (Xcode 27). Xcode 27 needs a macOS version that the 2019 Intel MacBook Pro may not run, so App Store builds must come from the cloud (or a newer Mac).
- App Store Connect: app record, privacy policy URL, support URL, screenshots, age rating, export compliance (no encryption beyond HTTPS).

## Never

- Never rename the GitHub repo. The URL would change and users would lose their saved data.
- Never seed fake data into a real user's account.

## Open items for launch

- **Remind Adnan:** he needs to decide the publisher name and the support/privacy contact email, then build the privacy policy and support pages.
- Trademark check for "STRENZ" with an Egyptian lawyer. No fitness app with this exact name was found, but Inomitec GmbH (Germany) holds active "Strenz" trademarks (Germany, UK, WIPO; classes 8, 9, 20, 35), so ask about Europe. "Strenza" is used by other fitness apps: avoid that spelling.
- Custom domain (strenz.com is taken; strenz.app, strenz.fit, getstrenz.com and strenzapp.com looked free in December 2026; @strenz on Instagram is taken). Moving domains loses localStorage, so users need backup → restore.
- iPhone wrapping is done in `ios-app/` (see above). Still needed: $99/yr Apple developer account, cloud builds + TestFlight. Google Play ($25) not started.
- Apple Watch app: after the iPhone app works on a real phone.
- Later: Arabic for the run share card and voice cues (the workout card is done).
- Outdated test check (not an app bug): t2 "cannot change type of a done set".
