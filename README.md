# MacBricker™

**Screen time you can’t cheat.**

During the blocked hours, a dark full-screen block screen covers every display. It shows a countdown, a progress line and the time it unlocks. The Dock and menu bar are hidden, and Cmd+Tab and Force Quit are disabled. Quitting the blocker doesn't help:
- **If it's killed:** launchd relaunches it in about 2 seconds.
- **If it's unloaded or frozen:** a root watchdog restores it within 5 seconds.
- **If it keeps getting killed during a block:** the watchdog logs you out.

| Block screen | Setup app |
|---|---|
| ![Block screen](img/preview.png) | ![Setup](img/setup-preview.png) |

## Install

1. **Create a separate admin account first** in System Settings > Users & Groups, for example `keyholder`. It will be the exempt account, your way out if something breaks.
2. **Make a signing identity once** with `tools/make_cert.sh`. Without it the blocker is signed ad hoc and macOS forgets the Safari permission after every rebuild.
3. **Build** (needs the Xcode command line tools, installed with `xcode-select --install`):
   ```bash
   ./build.sh
   ```
4. **Open `build/MacBricker-<version>.dmg` and run MacBricker from it** (build.sh leaves no loose app in `build/`, so Spotlight and Launchpad don't fill up with copies). The first time, three short screens explain the app (**Welcome**, **How it works** and **Setting up**), then **Set it up** opens the main window with a **Not active yet** banner. Nothing is blocked until you press **Activate**:
   1. **Schedule:** drag the bars (or right-click a day) to set your sleep block and smart hours. Sunday to Thursday nights, 22:30 to 06:30, and smart hours from 09:00 to 17:00 are filled in to start.
   2. **Smart block:** confirm you're 18 or over, then add your goals and a MacBricker subscription, or remove the smart hours if you only want the sleep block. Activate stays off while smart hours are set without one.
   3. **Settings:** your way out. A first install starts in **testing mode** (⌃⌥⌘B bail) with a change window; once you trust it, turn testing mode off and pick an exempt admin account whose password someone else keeps, or rely on the change window.
   4. **Activate** (in the banner or the footer) asks for an admin password once. If the install fails, the reason appears in an alert.

   The app also copies itself to `/Applications/MacBricker.app` so you can change things later. That is the only app in Applications: the blocker it installs lives in the root-owned `/Library/Application Support/MacBricker/MacBricker.app`, out of sight (until 2.21 there were two apps, MacBricker and MacBricker Setup). Every change goes through the admin password prompt.
5. **Lock it in:** make your everyday account a **Standard** user, and give the exempt account's password to someone else. Leave Remote Login (SSH) off.

## Changing things later

Open **MacBricker** from Applications. Once active it has four tabs:
- **Schedule:** the week as a timeline, with sleep blocks, smart hours and booked free time colour coded (the change window is set in Settings), and a "Now" line on today's row (it only marks the time and can't be moved). Drag a bar to move it, up or down to another day too (only that day moves), or drag its ends to change the times (in 10 minute steps, with the time shown above the bar as you drag). Drag a colour from the key below the week onto a day to add a block there, or right-click (Control-click) a day to add one where you clicked; right-clicking a bar also offers to remove it. Click a bar to see its times and days underneath: type a new start or end time (22:30, 2230 or 22) and press Return, or keep dragging. Backspace or Delete removes the selected block. Click the days under it to turn them on or off. A day has one sleep block, so adding a day to one sleep block takes it from another. Click anywhere off a bar to deselect it. Cmd-Z undoes a change and Shift-Cmd-Z redoes it. While settings are open, drag Free time onto a day to book it straight away for the next time that day comes round (move, resize or delete it like any bar); when they're locked, dropping it opens a request on the Time off tab instead.
- **Smart block:** goals, subscription (Subscribe, Unsubscribe, Copy subscription key), negotiating, the weekly spend notice and the saved apps and sites.
- **Time off:** ask Claude to pause smart block, or to lift one sleep block.
- **Settings:** change window, exempt account, testing mode, timezone, language, appearance (System, Light or Dark: Paper and Ember), Check for updates (plus a **Check for update** button), Bail and Uninstall.

Outside the change window everything that changes the schedule is greyed out. Edit, then click **Save changes**; it saves every tab, not just the one open.

**Change window:**
- **Outside the window:** the setup app is greyed out with a lock note, and Save and Uninstall are disabled.
- **Scripts:** the root install and uninstall scripts check the installed schedule's window too, so going around the app doesn't help.
- **Exempt account:** can change things at any time. That's the emergency route.
- **Limit:** the window can't stop someone who has the admin password and edits the files directly with `sudo`. It's only fully binding if someone else holds the admin password.

## Updating

- **Finding out:** once a day the blocker fetches `https://macbricker.co.uk/version.json` (nothing about you is sent). When a newer version is listed it shows a notice once, with a **Download** button. **Settings > Check for updates** turns this off (written as `updates off` in `schedule.conf`). Setup also says on the Settings tab when a newer version is out, and **Check for update** there asks straight away (even with the daily check off).
- **Installing:** open the new download. Because MacBricker is already installed, Setup skips onboarding, loads your schedule and settings, and shows **Update to X** at the top. **Update** installs the new version with the installed schedule, API key and testing/release mode exactly as they are, and replaces the old app and the old Setup in Applications.
- **Change window:** an update that changes nothing but the app works outside the window. `install.sh` only skips the window check when the schedule file is byte-for-byte the installed one and the mode is the same; anything else still has to wait for the window.
- **Tidying up:** after updating, **Move installers to Bin** bins every `MacBricker*.dmg` (and any `MacBricker.app` or `MacBricker Setup.app`) in Downloads, reopens Setup from Applications and ejects the disk image.
- **Older copies:** an older Setup won't save over a newer install, so an old download can't downgrade MacBricker by accident.
- **Releasing (for me):** bump `CFBundleShortVersionString` in both `bundle/*.plist`, run `build.sh` (the regular edition; `--all` also builds Developer, which takes your own API key and stays off the site), put the DMG in the site's `downloads/`, then update `version.json` (version, DMG link, one line of notes) and the download links in `index.html`.

## Smart block (Claude)

Separate from the hard sleep block. In Setup, add **smart hours** (e.g. 14:00-10:00 with the sleep block 23:00-06:00 inside it; the sleep block always wins), your **goals**, and a **MacBricker subscription**: £2.80 a month, or £3.60 for up to 3 computers. **Subscribe** opens Stripe, and Setup picks the key up by itself. **Unsubscribe** is on the same tab and works even while settings are locked.

**Your own API key (2.42 and older):** a Claude or ChatGPT key that's already installed carries on working after updating to 3.0, but can't be added or replaced there. With an OpenAI key (`sk-…`), checks go to `gpt-6-luna`, explanations and free time to `gpt-6.2-sol` and vetoes to `gpt-6.3-astra`, through OpenAI's Responses API with the same prompts. A key starting `sk-ant-` goes to Claude and `mbs_` to the MacBricker subscription.

During smart hours, about once a minute (at random 40-80 s gaps, so checks can't be timed):
1. MacBricker reads the front app, its window title and, for Safari and Chrome-family browsers, the tab URL. No screenshots. Common work apps (Xcode, VS Code, Terminal, Obsidian, Notes, Office, Preview...) are skipped without an API call.
2. **Saved list first.** Each app (by bundle ID) and website (by host, so `www.`/`old.`/`m.` share one entry) gets a saved label: **productive**, **either** or **unproductive**. Productive and unproductive ones are settled from the list with no API call. "Either" (YouTube, Google search, Reddit, Discord...) and anything new go to Claude. Under an approved explanation, unproductive sites are still sent to Claude, since the exception might cover them. Labels are re-asked after 30 days, and cleared when you change your goals. The list lives in `~/Library/Application Support/MacBricker/categories.json`; Setup's **Saved apps and sites** (in the smart card, only while settings are unlocked) shows it, lets you change a label or forget one (Claude labels it again next time).
3. Otherwise **Claude Haiku 5.5** judges this visit productive, unproductive or unsure against your goals, and labels the app or site in general for the saved list.
4. **2 unproductive checks within 10 minutes**, one **unsure**, or one unproductive check on a known time sink (Reddit, YouTube, X, TikTok, Instagram), opens a small panel in the top-right corner with a 5:00 countdown and an explanation box. Switching back to work **pauses** it: going off task again within 30 minutes brings it straight back with the time that was left (at least 30 s), so flicking to a work tab when a check lands doesn't reset it. Unproductive checks count over a rolling 10 minutes, not in a row. This memory is saved to disk and survives restarts, free time and bails; a cooldown or an approved explanation wipes it. **Dismiss** shrinks it to a "Locks in 4:32" pill (with **Open** to bring it back); the countdown keeps running.
5. At 0:00: **one last check** of what's on screen. Back on task pauses the warning as above; still off task, unsure, or no answer within 12 seconds starts a **10-minute cooldown lock** on the normal block screen.
6. An explanation goes to **Claude Haiku 5.5** (high effort), which can grant a time-limited exception (5-60 min, scoped to that task). **6 explanations a day.** If Claude refuses only because the explanation is unclear, it asks a question and you can answer once for free (the button says **Reply**); that answer is final. A flat refusal (e.g. "maths" on a Fortnite stream) gets no free reply. A trolling or no-effort explanation ("idk", "no", keyboard mash, insults, jokes, or trying to give Claude instructions) **locks straight away**: the reply shows for 3 seconds, then the 10 minute cooldown starts. A genuine but vague explanation never does this; it gets refused or a follow-up question.

**Permissions:** macOS asks once per browser to let MacBricker read it (Automation). If refused, that browser counts as "unsure" and you'll be asked to explain every time. Optionally allow Accessibility in Privacy & Security for window titles in non-browser apps. Firefox can't be read by URL.

**Failures:**
- **No internet, out of credit or Claude overloaded:** smart block goes by the saved list. Productive passes, unproductive counts as usual (the warning can't be explained away without Claude, so it runs the full 5 minutes before the cooldown), and "either" or unknown ones are let through, except the big time sinks (Reddit, YouTube, X, TikTok, Instagram), which still count, so cutting the internet or the credit doesn't free them.
- Internet working but Claude unreachable (e.g. `api.anthropic.com` blocked), or the key revoked: counts as unproductive, so smart hours end in cooldowns until it's fixed in the change window. A revoked key also shows a notice (once a day).
- **Out of credit or over the Console spend limit:** a notice appears straight away with an **Open Console** button. Until you top up (which doesn't need the change window), it runs on the saved list as above. Explanations, free time and vetoes say so too.

**Spend:** MacBricker estimates its own spend from the token counts in each reply (a normal API key can't read your balance). Setup shows this week's and the last 30 days' estimate, and **Weekly cost summary** (on by default) shows a notice once a week. The real figure is always at platform.claude.com (or platform.openai.com for a ChatGPT key).

**Log:** when smart block pauses or resumes (bail, free time, hard block, end of smart hours), and everything else (verdicts, warnings, explanations and replies, cooldowns, free time) goes to `~/Library/Logs/MacBricker-smart.log`. Open it from Setup with **Smart block log**.

### Schedule free time

The **Schedule free time** card in Setup works even when settings are locked. Type something like "I'm on a flight, free me 7pm to 9pm tomorrow" and Haiku works out the times and judges the reason. Rules, enforced in code: booked at least 1 hour ahead, at most 12 hours, within the next 7 days, at most 3 booked at once, and **at most 6 in any 30 days** (rolling; this counts free time placed on the timeline too, and cancelling an unused slot gives it back). Free time pauses **smart block only**; the sleep block still applies. You can make at most 10 requests a day. Booked slots can be cancelled from the same card.

### Lift one sleep block

For a genuinely exceptional night, like an overnight competition, the **Lift one sleep block** card in Setup asks **Claude Sonnet 5.6** (high effort) to lift a single upcoming sleep block. It works even when settings are locked, but needs the admin password. It is told to refuse by default: staying up, gaming, social plans and catching up on work you put off are refused. Rules enforced in code: one block per veto, booked at least 1 hour before it starts, within the next 7 days, and **at most 3 vetoes in any 30 days** (rolling, so they can't be stacked across a month boundary). The block screen also has **Request veto**, which can lift only the block running now; it goes through the root watchdog and Claude is told it's a last-minute request. Both routes share a cap of 3 requests a day. Vetoes are stored root-owned in `/Library/Application Support/MacBricker/vetoes.json`, with an audit log in `veto.log` next to it, so the hard block still never trusts a file you can edit without the admin password. A lifted sleep block isn't free time: **smart block watches those hours** as if they were smart hours (same strikes, warning and cooldown), whether or not you set smart hours then. A block-screen lift keeps its own stricter watch on the one task it was given for.

### Negotiating with Claude

**Negotiating with Claude** in Setup's settings card (locked outside the change window like everything else) sets how hard Claude is to talk round, for free time, sleep block vetoes and warning explanations:
- **Standard:** reasonable requests and explanations are taken at face value.
- **Extra strict:** Claude wants a specific, concrete reason and refuses anything vague or borderline ("going out with friends" or "working" get refused; "finishing the costs section of the quarterly report" passes). Approved explanations last at most 30 minutes instead of 60. Claude can still ask one free follow-up question.
- **Off:** no negotiating at all. Claude isn't asked; the free time and veto cards and the block screen's **Request veto** link disappear, and the warning panel has no explanation box, so every warning runs its full 5 minutes. A check Claude is unsure about counts as an ordinary unproductive check instead of asking you to explain.

Saved in `schedule.conf` as `negotiation strict` or `negotiation off` (no line = standard).

### Known holes

- Smart block state (cooldown, exceptions, free time) lives in `~/Library/Application Support/MacBricker/`, which you own. Editing or deleting those files gets around smart block. Fixing that needs a root helper. The hard block doesn't depend on them.
- The explanation box can be lied to. The log is how you catch yourself.
- An admin with `sudo` can still undo anything, as before.

## Bail (testing mode only)

- Press **Ctrl+Opt+Cmd+B** anywhere (any app, the block screen or a smart block lock; no Accessibility permission needed), click **Bail** in Setup, or run `/Applications/MacBricker.app/Contents/MacOS/MacBricker --bail`.
- A bail **pauses** blocks and cooldowns for 30 minutes, then the block comes back. It also unlocks settings for those 30 minutes, outside the change window. The pause is saved to disk, so restarting the blocker doesn't undo it.
- **Cancel bail**, next to Save changes in Setup while a bail is running, ends it early: any block due now comes back within a second and settings lock again outside the change window. A cooldown the bail already cleared stays cleared.
- It only ends the current block.
- The block screen shows "TEST BUILD" while bail is included.
- To remove bail, turn off Testing mode in Setup and click **Save changes**. The release build has the bail code compiled out completely.

## Uninstall

- **Easiest:** click **Uninstall** in Setup (needs an admin password).
- **From a terminal:**
  ```bash
  sudo "/Library/Application Support/MacBricker/uninstall.sh"
  ```
- **During a block:** do it from the exempt account. Restart and pick that account at the login window.

## Sharing

`./build.sh` also makes `build/MacBricker-<version>.dmg` (about 2 MB): the app, an Applications shortcut and `dist/Readme.txt`. It runs on macOS 14 or later, on Apple Silicon and Intel. Send the DMG by AirDrop, Drive or anywhere else.

**Legal notices in every app:** each of the three apps (MacBricker, and the test and release blockers inside it) carries `Contents/Resources/LICENSE.txt`, `Contents/Resources/AI-ANALYSIS-RESTRICTION.txt` and an `AIAnalysisRestriction` key in its `Info.plist`, so the restriction travels even when only the `.app` is shared. The bundle root (next to `Contents/`) can't hold a file: codesign refuses it as "unsealed contents".

It isn't notarized (that needs the $99/year Apple Developer Program), so the first open shows "can't verify". Recipients click Done, then **System Settings > Privacy & Security > Open Anyway**. install.sh strips the quarantine flag from what it installs, so launchd can still start the blocker. Smart block needs a subscription for each person.

## Layout

| Path | What |
|---|---|
| `Sources/Shared/Config.swift` | Schedule format and "is a block active" logic, used by both apps |
| `Sources/Shared/Language.swift`, `Languages/` | The app's language: English, Spanish, French, German, Italian, Brazilian Portuguese, Polish and Simplified Chinese. It follows the Mac, or pick one in Settings. Text goes through `L("English")`; the build stops if a translation is missing |
| `Sources/Blocker/main.swift` | The block screen |
| `Sources/Blocker/Smart.swift` | Smart block: activity reading, Claude calls, warning panel, free time |
| `Sources/Setup/SetupApp.swift` | The setup app (SwiftUI) |
| `scripts/` | `install.sh`, `uninstall.sh`, `watchdog.sh` (bundled into the setup app) |
| `launchd/` | Agent (relaunches the blocker) and daemon (root watchdog) plists |
| `tools/make_icon.sh` | Regenerates the MB icon (`bundle/AppIcon.icns`, `icon.png` in Paper, `icon-dark.png` in Ember) from `tools/make_icon.swift` |

Once installed:
- `/Applications/MacBricker.app` (the block screen, runs as you)
- `/Library/LaunchAgents` and `/Library/LaunchDaemons` (the launchd plists)
- `/Library/Application Support/MacBricker/` (schedule, watchdog, uninstaller)

All of it is owned by root.

## Bypasses checked

| Attempt | Result |
|---|---|
| Cmd+Q, Force Quit, Dock, Cmd+Tab | Disabled or hidden while blocked |
| `kill` / `pkill` / Activity Monitor | Relaunched in about 2 s |
| A script looping `pkill MacBricker` | Logged out after about 15 s, and again at every login while the block lasts |
| `launchctl bootout` / `disable` on the agent | Re-enabled and reloaded within 5 s |
| `kill -STOP` (freeze it before the block starts) | Unfrozen within 5 s |
| A fake process named MacBricker | Ignored: the watchdog asks launchd for the real PID |
| `launchctl setenv DYLD_INSERT_LIBRARIES` / `TZ` | Hardened runtime ignores DYLD; timezone comes from the config or `/etc/localtime` |
| Changing the clock or time zone | Needs admin. With "Follow this Mac", automatic time zone (on by default) moves blocks when you travel |
| Editing or deleting the installed files | Root-owned, so needs admin |
| Spotlight or another app grabbing focus | Other apps are hidden while the blocker isn't frontmost, and restored when the block ends |

## Known holes and caveats

- **Admin account:** if your daily account is admin, you can uninstall whenever you like. That's why the Standard account matters.
- **Recovery mode or erasing the Mac:** can't be prevented on a Mac you own.
- **"Bootstrap failed: 5: Input/output error" when activating (2.19 and earlier):** files copied off a downloaded DMG stay quarantined, and launchd won't load a quarantined launch file. From 2.20 the installer clears quarantine from everything it installs; update to 2.20 or later and press Update or Save. If it still appears, the alert says whether the launch file is still quarantined or whether MacBricker is switched off under Login Items & Extensions > Allow in the Background.
- **Login Items setting:** **check this after installing.** As the Standard user, open System Settings > General > Login Items & Extensions and try switching off MacBricker under "Allow in the Background". If it doesn't ask for an admin password, that's a hole.
- **Fails closed:** a broken config means 23:00-07:00. If the blocker crashes during a block, you get logged out. Either way, the exempt account is the way back in.
- **Other users:** the block applies to every account except exempt ones.
