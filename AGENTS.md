# dig&run Playlist Studio

Follow the user's Playlist Studio brief for research, recording identity, tempo evidence, artwork and publishing.

## Publishing is one task

- Unless the user explicitly limits scope, every authorized playlist update must be reflected in Spotify, the app catalogue and the research register in the same task. Never finish a Spotify-only update while the app remains stale.
- Use `spotify-playlists.json` and each collection's `spotifyPlaylistId` as the permanent collection-and-cadence identity. Update the same playlist. Names, descriptions and track changes must not create another copy.
- Read current Spotify contents before changing either side. Preserve user additions, removals and order. Reconcile against the last registered track IDs; ask only about genuine concurrent conflicts.
- Mirror the complete published track order in `catalog.json`. Keep unknown or conflicting tempos visibly flagged; do not hide user additions or invent a BPM to fit a band. Retain removed research in draft/history, without silently restoring it to Spotify.
- Keep unpublished candidates separate from published selections. A missing official Spotify edition must not cause the Listen button to create a personal copy.
- Preserve approved artwork. New editions use `artworkPending: true` until their covers are separately approved.
- Update the register, build version and affected tests. Verify track IDs/order/counts, fixed Spotify links, cadence visibility, mobile layout and the deployed app before reporting completion.
- Do not add background jobs or claim continuous automatic mirroring unless it is explicitly requested, implemented and verified. These rules require the agent to publish both sides together.
