# Middlemarch: A Web of Lives — Demo 0.6

Two independent character routes through Book I, Chapters I–II. This version adds presentation only; no literary beats, scenes, discoveries or permissions have changed.

## Changes in 0.6 — literary title cards

- Classical cream-and-gold cover implemented in CSS, with real selectable text and system font fallbacks.
- `title_cards.js` manages first-entry cards and queues Book, Chapter and selected location cards. `build_demo.py` extracts book labels for implemented chapters directly from the XML; no future book titles are published.
- Book and Chapter cards wait for Continue, Enter, Space or Escape; location milestones (Drawing-room, Tea table) auto-dismiss after three seconds or can be skipped. Movement, journal and passage advancement pause while a card is visible. Reduced-motion preference is honored.
- Title acknowledgements are independent per character, stored as `titleSeen` in the existing save. Older routes infer acknowledged entries from their existing scene progress. A reload during an unacknowledged card restores that card. No title unlocks a collectible or changes the narrative state.
- The cover, title cards and responsive layouts are interpretive UI, not facsimiles of the printed edition. No new dialogue or plot is added.
- Build: `python build_demo.py path/to/Middlemarch.xml`. Standalone `index.html` includes all code and data, with no network requirement. Test: `python test_title_cards.py`, `python test_demo.py`, `python test_chapter2_mobile.py`. Tests use Chromium and simulated storage on about:blank; real Safari and physical phones remain unverified.

## Earlier release notes


A source-grounded, offline-capable browser RPG prototype for Book I, Chapter 1. Two independent playable routes (Dorothea and Celia) share a persistent collection. The game does not add dialogue, plot branches or invented historical claims.

## Changes in 0.4 — estate exploration and sound

- Added a second, outdoor Canvas map with a house facade, paths, garden beds, trees and collision-aware movement. All artwork is original procedural pixel art. The layout is illustrative, not a factual reconstruction.
- After the opening passages and before starting the sisters' conversation, approach the glowing doorway at the bottom of the sitting-room and press E or Interact. To return, approach the house entrance in the grounds. Story interactions remain inside. The door is closed during the protected conversation arc; travel does not advance text, unlock discoveries, or create fictional encounters.
- Each route now saves its own area as well as position. Old saves without an area default to the sitting-room; the same storage key is retained. Browser origin restrictions still apply.
- Added `audio.js`, a Web Audio API synthesizer playing three original short instrumental loops (title, sitting-room, grounds) and discovery, passage and travel cues. Sound is opt-in after a user gesture, with mute and volume controls; volume preference is retained, but sound starts disabled on a new page load. Music is attenuated while reading or using a modal and suspended on a hidden tab. No samples, network or commercial soundtrack is used.
- Chapter 1 literary JSON remains byte-for-byte identical to 0.3: 41 quotation fragments, 19 curated discoveries, independent routes and original spoiler rules. No new chapters, dialogues, events or collectibles were added.

## Changes in 0.3 — period-inspired typography

- Classical English book typography for title, menus, HUD, journal and literary text, using locally available Baskerville / Garamond / Palatino / Georgia fallback stacks. No fonts are downloaded, embedded or redistributed. Actual face varies by operating system.
- Fine double rules around the subtitle, more restrained title shadow, larger readable menu and journal labels, and comfortable line spacing for original passages. Keyboard keycaps keep a simple sans-serif face.
- Existing artwork, literary data, narrative state machine, collection, and storage key are unchanged. No soundtrack is included yet.

## Changes in 0.2 — game-first UI

- Removed persistent sidebars; the game viewport stays the same size on desktop when dialogue opens.
- Compact player/location HUD, bottom tool bar, original pixel portraits, and bottom dialogue overlay. On narrow screens the dialogue is below the room for legibility.
- Journal opens as an inventory-style modal with category tabs, shared/current-character scopes, anonymous locked slots, and clickable original-text evidence. J toggles it; Escape closes it or returns to the menu when no modal is open. Movement and dialogue advancement pause while a modal is open.
- No change to the generated Chapter 1 literary data, attribution overrides, unlock conditions, or narrative sequence. The generated `chapter1.json` was verified byte-for-byte identical to 0.1. Storage key and save format are unchanged; persistence across versions requires the same browser origin. Separate downloaded file URLs may not share storage.
- Original pixel artwork is still provisional and interpretive. This release does not implement additional chapters or a town map.

## Play

Open `index.html` in a modern browser. It is self-contained and uses no CDN, third-party game engine, server, API, or external assets. For consistent browser storage behavior, from this folder run `python3 -m http.server 8000`, then visit `http://localhost:8000/`. Keep using the same browser and origin for the same save. No account is needed.

- Choose either sister, read the opening, approach the glowing interaction marker with arrow keys/WASD or by clicking/tapping the floor, and press E or click Interact.
- Advance original passages with Continue/Enter; the chapter is split into three continuous scene segments: conversation, cabinet/jewels, and reflection/reunion.
- Open the Narrator's archive at a safe point to discover historical references, Lausanne and family background. These are narrator-only entries, not character knowledge.
- Open Journal (J) to inspect original evidence and switch between Shared collection and Current character.
- Menu (Escape) saves your current progress and works at any point. The other role is unavailable during a protected scene; after completing the chapter, the other role becomes available. Unlocks never disappear on a role switch. Reset demo explicitly clears both saves.
- A full demo collection requires both routes and the optional narrator archive. 19 curated entries are attainable; this is not a claim of exhaustive coverage of the chapter.

## Structure and rebuild

| File | Purpose |
|---|---|
| `build_demo.py` | Extracts quotation fragments, selected narration and curated collection evidence from the TEI XML. Standard library only. |
| `chapter1.json` | Generated literary/game data: role IDs, ordered text beats, source references, role visibility and unlocks. |
| `index.template.html` | UI structure. |
| `style.css` | Responsive styling. |
| `game.js` | Canvas room and grounds, sprites, collision, pathfinding, travel, narrative state and localStorage. |
| `audio.js` | Original synthesized soundtrack and cues, scene selection, sound preferences. |
| `index.html` | Generated standalone playable version. |
| `test_demo.py` | Playwright smoke/integration test for both routes and collection. |

Rebuild after edits to source/configuration:

```sh
python3 build_demo.py /path/to/resolved_Middlemarch.enriched-3-3-3.xml
```

The input XML is intentionally not redistributed in this package. The generated JSON includes its SHA-256. Rebuild against the final XML once received; paragraph indexes and quote IDs must be revalidated against that version. For future chapters, migrate the chapter-specific curated configuration from the compiler into separate scene manifests. Do not hard-code novel content in the engine.

## Literary provenance and editorial limitations

- Source: George Eliot, *Middlemarch*, Cabinet Edition (1878; originally 1871–72). George Eliot Archive, edited by Beverley Park Rilett, https://GeorgeEliotArchive.org. The provided XML identifies its license as CC BY-NC-SA 4.0 (https://creativecommons.org/licenses/by-nc-sa/4.0/). Preserve attribution and applicable license requirements on reuse. No private editor metadata or full XML included.
- The chapter contains 41 active quotation tags (q00004–q00044): 39 spoken fragments and 2 private thought fragments (q00042/q00043). Some fragments from the same turn are shown separately. Excluded annotation comments are not dialogue. All displayed literary passages are extracted, not generated. Some narration is excerpted, not the entire chapter or epigraph.
- Two local attribution overrides: q00019 is assigned to Dorothea (context: “Dorothea shuddered slightly”); q00034 to Celia (continuation of Celia's turn). Both XML original attributions are preserved in JSON metadata; the source XML is unchanged. Confirm editorially before release.
- Speaker IDs alone do not establish listeners, scene boundaries or access to interior thought. The three scene groups, visibility and collectibles are manually curated for the demo. Historical references are labeled as references, not as externally researched historical descriptions. Mr. Brooke and Madame Poincon are mentioned, not physical encounters.
- Pixel room, furniture arrangement, sprites, movement, collection titles, and UI instructions are interpretive design, not novel facts. No fictional dialogue or story events are added. The map contains a sitting-room and illustrative estate grounds, not an open town. The opening is an excerpt and not a complete transcription of all Chapter 1 narration. A few mixed-perspective passages are omitted from the character routes rather than exposing another character's private knowledge.
- Anti-spoiler protection is a presentation feature, not security: the complete demo data is in the offline HTML. Undiscovered titles are not displayed, but someone inspecting source code could find them. The prototype does not model an entire novel timeline.

## Verification

The two-role flow was exercised with Playwright/Chromium: movement and pathfinding, quote attribution overrides, exclusion of the other character's private thoughts, protected switching and restore, shared collection, separate character knowledge, deduplication, all 19 entries collectible, and mobile layout without horizontal overflow. No JS page errors occurred on the tested paths. The 0.2 tests additionally exercise hidden-by-default journal, keyboard open/close, anonymous locked slots, category filtering, source evidence selection, unchanged dialogue on journal close, and mobile journal overflow.

The sandbox browser blocks direct navigation to `file://` and `localhost`; the test loads the same standalone HTML via `set_content` with an in-memory localStorage shim and reconstructs saved state in a new page. The application's native localStorage persistence and Safari behavior need a real local browser check. The test requires Python Playwright and Chromium; adjust `executable_path` if needed. `test_demo.py` includes this sandbox-specific storage shim.

## Scope

Demo only. Next steps: validate the final annotations, move manual curation into separate manifests, design reusable scene and knowledge schemas, and improve game art/animations and navigation before scaling to other chapters.

0.3 verification: re-ran both routes, verified identical chapter1.json and game.js against 0.2, checked mobile layout at 390 × 844 CSS pixels and tested touch tap-to-walk, interact, journal, and menu with Chromium mobile emulation. Physical iOS/Android devices remain untested.

0.4 verification: Playwright/Chromium passed desktop round-trip travel, position and area restoration through simulated storage, no additional collection or text progress from travel, audio context running after opt-in, music scene selection, journal ducking, mute, protected exit, both complete story routes, all 19 entries and emulated mobile touch round-trip travel and conversation. No desktop JS errors. Actual sound quality and physical-device audio/behavior still require human testing. The score is intentionally a lightweight synthesized prototype, not a finished musical production.

## Demo 0.5 — The Dinner at Tipton Grange

Chapter I data is unchanged byte-for-byte. Chapter II adds three scene groups (dinner, the sisters' private drawing-room conversation, and tea), 67 active XML quotation fragments (108 across both chapters), and 24 curated collection entries (43 across both chapters). Continue at the Chapter I completion screen or choose another character. The two character saves remain independent; a previous 0.4 Chapter I completed save is converted to the Chapter I checkpoint on the same browser origin. Chapter II opens at the dinner scene; subsequent scene transitions are automatic and the player approaches each interaction marker. Existing grounds, audio, journal, touch controls and chapter-specific scene protection are retained. New indoor rooms and portraits are interpretive procedural art. Chapter II is a curated adaptation of the original passages, not a full transcription of every paragraph; there are no invented dialogue lines or plot events.

The dinner and sisters' conversations are shared; the tea-table exchange is presented to Dorothea only because Celia's presence during that exchange is not established explicitly. Celia instead reads the exact reported conversation involving her in paragraph 63, without Sir James's private thoughts. The two sisters' private perspectives are isolated. The additional narrator archive passage is available after completing Chapter II with at least one role. Collected material stays visible globally and does not change the other role's knowledge. Historical items are references from the supplied text, not independent historical fact-checking. Mr. Brooke retains his original collection ID so he is not counted twice; historical people are filed under History, not encountered NPCs.

The provisional Chapter II manifest is in `chapter2.py`; the build extracts `chapter2.json` from the same XML. `scene_art.js` adds the procedural room layouts and the male sprites/portraits. The standalone HTML combines both chapter manifests without network access. Two additional local attribution corrections, q00062 and q00063 (both attributed to Celia in the file, but spoken by Sir James according to adjacent narration), preserve the original attribution in metadata. q00047's missing opening quotation mark is preserved as supplied. The excluded q00099 appears in the source paragraph as Celia's private thought and is treated as such, not a spoken quotation. q00100 is a hypothetical quotation in narration, not spoken dialogue, and is not made a playable utterance. Final XML must be revalidated; original source is not modified. In addition to the prior scope limitations, the current game engine is still a small handcrafted prototype, not yet a general-purpose 86-chapter engine. The passage selection and audience visibility require literary review before publication.

0.5 verification: `test_demo.py` passed both chapter routes for both characters, all 67 active Chapter II quotations observed across routes, 43/43 reachable discoveries, scene protection across a reconstructed save, narrator-only gating and original travel/audio/journal/touch regression checks. `test_chapter2_mobile.py` passed simulated v0.4 completed-save migration and Chapter II touch entry/History discovery in Chromium mobile emulation. See `test-results.txt`. Neither real-device Safari nor native cross-file localStorage persistence is verified.

## 0.6 acceptance results

All three Chromium test scripts passed (including two full character routes, 43/43 collection, audio, mobile input and title-card migration). Chapter I and II JSON are byte-identical to Demo 0.5. See the included test logs.
