# dig&run development

The app stays static on Render. No framework, database or extra hosted service is required for these features.

- `index.html` renders the catalogue and opens permanent Spotify playlist links. It never creates a playlist on Listen.
- `app-features.js` adds the support placeholder, manual update control, artist views and personal Spotify additions.
- `artists.json` is fetched only when an artist is opened. Spotify IDs come from exact track credits. Short biographies carry their artist or label source. Others show the catalogue selection and a direct artist link. Photos are fetched only on demand while connected to Spotify.
- Spotify additions are read-only imports from the user's saved personal playlist copy. They are scoped by Spotify account in local storage on that device. They have no inferred BPM and never enter `accepted()` or change the shared catalogue. Sync failures preserve the last successful snapshot. No background polling or scheduled sync is added.
- The support button has no payment link yet.
- `build.json` and `APP_BUILD` in `app-features.js` and the version query on the CSS/JS links in `index.html` must receive the same new version on app releases. A foreground version check offers a refresh without clearing user storage. Regular app changes do not require reinstalling a Home Screen shortcut. iOS may still cache the shortcut's icon or name separately.
- The approved logo uses the final geometric vinyl-and-track SVG, flattened into solid vector paths with no luminance masks, filters or embedded bitmaps, in off-black (#3b3d36), exactly matching the wordmark, with a transparent exterior and transparent negative space for the header (lane lines, staggered marks, center gap, spindle hole and tonearm). Four concentric track bends sweep down the left and across the bottom; three staggered start marks are vertical. The spindle is centred and the tiny stylus tip is removed. Home Screen icons include maskable-safe padding. Home Screen and favicon backgrounds match the app paper (#eae4d5); the manifest splash background matches too. Header, favicon, Apple touch and Android manifest icons share this artwork. Icon and manifest URLs are versioned on artwork releases; existing iOS shortcuts may cache their icon separately. Future playlist cover edits are reviewed individually and must include a human presence.

## Checks

Install Playwright in a development environment and its Chromium browser. Serve the repository with `python -m http.server 8090`, then run:

```sh
python tests/browser_features.py http://127.0.0.1:8090/
```

Set `CHROMIUM_PATH` if using a separately installed Chromium executable. The test covers responsive layouts, artist loading, support messaging, deep links, read-only paginated Spotify additions, preservation of personal data, failure and retry behaviour, removals and update notices. Spotify responses are simulated; this does not prove access for a real user's developer allowlist/account.

The Playlist Studio in ChatGPT is an editorial workspace. Editing a Page does not directly write to the public app; ask ChatGPT to publish the intended changes, verify tempos, test and deploy. The catalogue automation remains paused.

## Cadence selections

The app bands are 165–168, 169–173, 174–178, 179–182 and the requested experimental 185–190 SPM. Each playlist has one fixed `range` and its own complete selection. The range selector shows only playlists assigned to that band; it never splits or relabels a playlist. Both full-time and half-time BPMs are supported. Empty bands remain honest empty states. Deep links and OAuth resume use the playlist’s canonical range, even if an old link requests another band.

Published editions are registered in `spotify-playlists.json` by collection ID, cadence and permanent Spotify playlist ID. Listen opens that official URL regardless of track/name/description changes or stale personal-copy storage. Editions without an official URL stay unpublished and cannot create copies. Personal additions remain scoped by account and collection; saved favorites and other local data are preserved. Deep links can use `?playlist=collection-id&cadence=169–173`.

Concrete Poetry has 30 tracks in 169–173 SPM. `tempoSources` preserves the reviewed metadata references and `durationSeconds` comes from each exact public Spotify recording. These are source checks, not full-track listening or running validation. The draft preserves research history separately from the Spotify mirror.

Ethnic Beats is a separate first listening edition at 169–173 SPM. Its published count follows the current Spotify playlist. Its brief and tempo-review limits are stored with the collection. Source checks are not a complete listening/arrangement/run test. `artworkPending` renders a plain text placeholder until a separate cover is approved. Concrete Poetry and previous personal Spotify copies remain unchanged.

Icon rendering: native-size lossless PNGs are rendered directly from the flattened vector. General Android/PWA icons and maskable icons have separate purposes and padding. Apple touch icons are provided at 120, 152, 167 and 180 pixels. Distinct asset filenames on this release avoid stale browser resources; an already installed iOS shortcut can still retain its OS-cached icon.

Home Screen release 2026-12-14.9 retains the app beige and off-black ink; the symbol diameter is reduced by 8% within the same tile, including the maskable export. The header vector and its display sizes remain unchanged.

Home Screen release 2026-12-14.10 uses approved full-tile variation 02: off-black ink extends to all edges, with beige track, hole and tonearm details. Native exports are opaque square tiles; each operating system applies its own corner/mask shape. The in-app circular SVG and app beige theme remain unchanged.

Home Screen release 2026-12-14.11 keeps full-tile variation 02 geometry and uses near-black #111111 with pure-white #FFFFFF details for higher contrast. The in-app circular logo and app colours remain unchanged.

Home Screen release 2026-12-15.1 uses the warm, stronger off-black #30322D and light beige #F2EBDD, with no orange. Full-tile variation 02 geometry, in-app logo and app colours remain unchanged.

## Publishing and mirroring

For every authorized playlist change, update Spotify and the app together. `catalog.json` mirrors the current published order, including direct Spotify removals. Unknown/contradictory tempos remain visible with a review flag, rather than disappearing from the mirror or receiving invented BPMs. `spotifyRemovedTracks` preserves prior research outside the active selection. `catalog.draft.json` retains unpublished research and is not a publishing manifest.

The 2026-12-19 release mirrors 18 official Spotify editions with 201 tracks, including all 13 newly created editions. Faster Bosporus research remains an unpublished draft. No cover was generated. This publication workflow is not a background synchronizer; future agent edits must reconcile both sides before completion.
