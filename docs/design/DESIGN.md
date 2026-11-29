# Design: concept v1

This file is the source of truth for how the overlay looks and behaves. The
visual mockups live on the design canvas
[Checklist Overlay Concepts](https://claude.ai/artifact/Edtsk559GrsBGTVhBQuw5U)
(private until its owner shares it). If the canvas and this file disagree, this
file wins; update both.

Assets in the repository:

- `assets/icons/*.svg`: the icons below, 24×24 viewBox (grip is 8×14).
- `assets/styles/overlay.qss`: the single application stylesheet.

## Principles

- Small and quiet: a 264 px wide panel in a corner of the game.
- No settings screen. Everything the user changes is done directly on the panel.
- The game keeps focus while the user ticks items. Only typing takes focus,
  and focus goes back to the game on Enter or Esc.

## Panel

| Part | Spec |
| --- | --- |
| Width | 264 px, height follows content |
| Background | `#111215` at 78 % opacity, fixed (not user-adjustable) |
| Border | 1 px `rgba(255,255,255,0.09)`, radius 8 px |
| Shadow | `0 6px 24px rgba(0,0,0,0.35)` in the mockups; **not built** (a drop shadow on a translucent top-level window needs extra margins and repaint cost) |
| Text | always fully opaque; only the background is translucent |
| Blur behind | none (Qt cannot blur what is behind a window on Windows without native calls) |

### Layout, top to bottom

1. **Tab row**: grip (drag handle), checklist tabs, `+` (add tab), a thin divider,
   then the pinned **Notes** tab with a note icon.
2. **Progress line**: `2/4` in accent, `· resets in 7h 12m` muted, then three
   24 px icon buttons: list style, lock, collapse. On the Notes tab it reads
   "Plain text · saved automatically" and the list-style button is hidden.
3. **Progress bar**: 2 px, accent fill (checklist tabs only).
4. **Objective rows** (checklist tabs) or a **plain-text area** (Notes).
5. **Add field**: "+ Add objective", Enter saves, Esc cancels (checklist tabs only).

## Colours

| Token | Value | Use |
| --- | --- | --- |
| panel | `rgba(17,18,21,0.78)` | panel background |
| text | `#E6E6E6` | objective text, active tab |
| text-strong | `#C9CCD2` | marker numbers and dots |
| muted | `#8A909A` | done items, inactive tabs, meta text |
| icon | `#9AA0AA` | icon buttons at rest |
| accent | `#E3B341` | active tab underline, progress, done markers, focus |
| danger | `#F08A7E` | "Delete tab…" in the tab menu |

Text contrast was chosen to stay above 4.5:1 on the panel colour; it has not
been measured over real game scenes.

## Type

Inter, falling back to Segoe UI.

| Role | Size / weight |
| --- | --- |
| Tab caption | 11 px / 600, upper case, 0.08 em tracking (tracking **not built**: Qt stylesheets have no letter-spacing) |
| Objective | 13 px / 400 |
| Meta (progress line, hints) | 11 px / 400 |
| Marker number | 10 px / 600, tabular figures |

## Tabs

- Checklist tabs are user-created. Active: text colour + 2 px accent underline.
  Inactive: muted.
- `+` opens an inline name field in the strip. Enter creates the tab and opens
  it; Esc cancels. A new tab starts empty, in bullet style, with no auto-reset.
- When there are more tabs than fit, the checklist part of the strip scrolls
  sideways. Notes never scrolls away.
- Right-click a checklist tab: Rename, Auto-reset (None / Daily / Weekly),
  Uncheck all, Move left / right, Delete tab… (asks for confirmation).
- **Notes** is fixed: always present, cannot be renamed, moved or deleted, has no
  menu, never resets. It holds one plain-text note.
- Defaults on first run: Daily (numbered, resets daily), Weekly (bullets, resets
  weekly), Notes.

## List style

Each checklist tab is either **numbered** or **bullets**, switched with the
list-style button; the button's icon shows the current style. The style is saved
per tab.

The marker is the checkbox. Clicking anywhere on the row ticks it.

| Marker | Numbered | Bullets |
| --- | --- | --- |
| Open | 18 px rounded square (4 px radius), 1.5 px `rgba(255,255,255,0.3)` border, number inside | 6 px dot in an 18 px box |
| Hover | border `rgba(255,255,255,0.6)` | dot in text colour |
| Done | accent square with a dark check | accent circle with a dark check |
| Focus | 2 px accent outline, 2 px offset | same |

Done rows: text muted with a strike-through. Row hover: `rgba(255,255,255,0.05)`.
Hovering a row also shows "edit" and "delete" links. Double-clicking a row also
edits it: Enter saves, Esc cancels.

## States

| State | Behaviour |
| --- | --- |
| Expanded | default, as above |
| Collapsed | tab row plus the progress line, which reads `2/4 Daily · next: <first open item>` |
| Locked | clicks pass through to the game; background drops to 55 %, tab row, add field and done items hidden, progress line reads `2/4 Daily · next: …`, lock icon in accent. The lock button alone stays clickable: press it again to unlock. The tray icon can unlock too (there are no hotkeys) |
| All done | the list is replaced by "All dailies done" with a "show list" link |
| Empty tab | "No objectives yet. Add the first one below." |

The panel remembers its position, collapsed and locked state, and the open tab.

## Other controls

- Drag the panel by the grip, the tab row background or the progress line.
- Right-click the grip: Hide overlay, Quit.
- Tray icon: click to show or hide; menu has Show/Hide overlay, Unlock overlay,
  Quit.
- While locked, the lock button is a separate tiny window laid over its slot
  (`UnlockButtonWindow`). It is not click-through and never takes focus, so it
  is the one spot on a locked panel that catches clicks.

## Reset times

Daily tabs reset at 00:00 local time, weekly tabs at 00:00 on Monday. Changing a
tab's auto-reset starts counting from that moment. The schedule is the
`ResetSchedule` extension point, so per-game reset times can be added later
without a settings screen.

## Icons

`grip`, `plus`, `list-numbered`, `list-bullet`, `lock-open`, `lock-closed`,
`chevron-up` (collapse), `chevron-down` (expand), `notes`, `reset`, `check`.
Stroke icons, 2 px on a 24 px grid. Colours are written into the files (icon
grey, accent for `lock-closed`, dark for `check`) because I have not verified
that Qt's SVG renderer honours `currentColor`.
