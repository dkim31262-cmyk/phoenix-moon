# Handoff: HeyGen lip-sync session

1. In the new session, upload: the song mp4, the 9 photos, `lyrics.json`, cover art.
2. `bash liveportrait/setup.sh` (or skip if only HeyGen shots are redone), then steps 1-4 and 7 from README.
3. Check the key works: `curl -s https://api.heygen.com/v2/user/remaining_quota` should not say Unauthorized
   (the proxy adds the key header; network secrets only reach sessions started after they were saved).
4. For each chorus shot: cut the shot's audio from `src/song_fixed.wav` (start 102.12 + shot t0, shot length),
   upload the photo (talking photo) and the audio, generate, poll, download to `$LP_DIR/anim/<key>--heygen.mp4`
   (remove or rename the LivePortrait clip for that key).
5. Render, make a contact sheet, check lips against the vocal, deliver.
