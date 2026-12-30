# Waybar Operations Manual

## 1. System overview

Waybar is the Sway status panel configured in `~/.config/waybar/config.jsonc`.
Its appearance is controlled by `~/.config/waybar/style.css`. Local helper
programs are stored in `~/.config/waybar/scripts/`.

The panel is arranged as follows:

| Position | Indicators |
| --- | --- |
| Left | Active Sway workspaces, Vigolzone weather, daily notes |
| Center | Clock and calendar tooltip |
| Right | Tray, notification history, audio, network, Bluetooth, CPU, backlight, temperature, power profile, battery, keyboard layout, screenshot, power menu |

## 2. Operator controls

### Workspaces

- Each output shows its own active workspaces.
- The label is the workspace index, rather than a dot.
- Click a number to switch workspace; scrolling is disabled.

### Gemini

- Click the Gemini icon to open Gemini in Chromium app mode using the existing
  Chromium profile, so the current sign-in and browser process are reused.
- To receive Gemini web notifications in SwayNC, allow notifications for
  `gemini.google.com` in Chromium's site settings. Chromium sends desktop
  notifications to SwayNC through the standard notification service.

### Duolingo

- Click the Duolingo icon to open Duolingo in Chromium app mode using the existing profile.
- The launcher enables Chromium touch events. This switch is process-wide rather than app-only when Chromium starts a fresh process; restart Chromium for it to take effect if a browser process is already running.
- Chromium extensions installed in that profile are available to the app window.

### Weather

- The left-side weather indicator shows current conditions and temperature.
- Hover over it for the apparent temperature, wind, update time, and five-day forecast.
- Data is requested from Open-Meteo for Vigolzone, Piacenza, every 15 minutes.
- No API key is required; an internet connection is required.
- A warning indicator and an error tooltip mean the request or response failed.

### Daily notes and task status

- The notes indicator shows the count of unchecked tasks. Hover to list all open tasks.
- Click it to open today's Markdown note in Zed.
- Notes are stored locally in `~/Documents/Notes/`, one file per day:
  `YYYY-MM-DD.md`.
- Add a task with `- [ ] Task description`.
- Mark it complete by changing the box to `- [x] Task description`.
- The notes indicator scans Markdown files in that folder, including subfolders,
  and refreshes every 30 seconds.
- New daily notes include `Attività` and `Appunti` sections. If today's note
  already exists without an `Attività` section, the launcher appends one without
  replacing existing text.

### Clock and calendar

- The center display shows local time.
- Hover over the clock for the styled month calendar.
- The alternate clock format shows the full date.

### Wi-Fi

- Click the network indicator to open `nmtui` in Foot.
- Choose **Activate a connection** to select a wireless network.
- Hover over the indicator to see the network name, IP, access point MAC,
  interface, gateway, signal strength, and frequency.

### Notification history

- The bell shows SwayNC's notification count.
- Click it to toggle the notification center, which displays notification cards.
- Right-click it to toggle Do Not Disturb.

### Bluetooth and power

- Click the Bluetooth indicator to open `blueman-manager`.
- Click the camera icon or press Print to save a full-screen PNG in
  `~/Pictures/Screenshots/`. A desktop notification confirms success.
- Click the power symbol to open wlogout. Its buttons use 3-pixel row and column spacing.
- The battery shows capacity and battery power in watts. `{power}` is the
  battery's charge/discharge rate, not total power drawn from the wall.

## 3. Script register

### `scripts/weather.py`

**Role:** Supplies the Waybar weather indicator and tooltip.

- Requests current temperature, apparent temperature, wind, and daily forecast
  from Open-Meteo for Vigolzone.
- Displays five forecast days after today, with weather icon, minimum/maximum
  temperature, and precipitation probability.
- Uses Python's standard library; no API token or extra Python package is needed.
- Waybar runs it every 900 seconds. Network or malformed-response errors appear
  as a visible warning in the panel and tooltip.

### `scripts/notes-status.py`

**Role:** Reports outstanding checklist items to Waybar.

- Reads `*.md` files recursively from `~/Documents/Notes/`.
- Recognizes unchecked Markdown boxes (`- [ ]`) as open and checked boxes
  (`- [x]` or `- [X]`) as complete.
- Shows the open-task count on the panel and the full open-task list in its tooltip.
- Waybar runs it every 30 seconds. Notes remain local; this script does not
  send their contents to a network service.

### `scripts/open-daily-note.sh`

**Role:** Creates or opens today's note when the notes indicator is clicked.

- Creates `~/Documents/Notes/` if needed.
- Creates today's Markdown file and its section headings if it does not exist.
- Adds the `Attività` section to an existing note only if that heading is absent.
- Opens the file with the `zeditor` command.

### `scripts/save-screenshot.sh`

**Role:** Saves a full-screen PNG from the Waybar camera button or Print key.

- Creates `~/Pictures/Screenshots/` if needed.
- Names captures with date, time, and sub-second precision to avoid overwriting.
- Requires `grim` (Arch package: `grim`). If it is unavailable or capture fails,
  a desktop notification reports the error. Notifications use matching camera,
  warning, or error icons.

## 4. Configuration and service intervals

Edit `config.jsonc` to change modules, commands, or polling intervals. Edit
`style.css` to change colors, spacing, typography, and tooltip appearance.

Current one-second updates are configured for CPU, backlight, temperature, and
battery. Weather polls every 15 minutes; the notes count polls every 5 seconds.

After changing Waybar configuration or styling, restart Waybar from the Sway
session for the changes to take effect. A Sway configuration reload alone does
not reload Waybar's configuration.

## 5. Idle and standby

Sway starts `swayidle` with these policies:

- Lock after 5 minutes without input.
- Turn all displays off after 10 minutes without input.
- Turn displays back on when activity resumes.
- Lock before any system sleep or suspend.
- Do not suspend automatically due to inactivity.

Closing the laptop lid is managed separately by systemd-logind. Its documented
defaults already match the requested policy: suspend on lid close normally,
ignore lid close when docked or when multiple displays are connected. No
system-level override was needed.
