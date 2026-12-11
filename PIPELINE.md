# autopost-media

Public media host for scheduled Vantrell / RareBull posts. Videos here are already public posts.

## Pipeline (cloud session)
1. Render a silent 1080x1920 30fps MP4 in the sandbox (cairocffi + ffmpeg). Example: `tools/vantrell_news_example.py <cfg.json>`.
2. Commit to `videos/YYYY-MM-DD-<brand>-<slot>.mp4` and push.
3. vidIQ `vidiq_video_upload` with url `https://raw.githubusercontent.com/stefansnco/autopost-media/main/videos/<file>`.
4. Voice: ElevenLabs speech (Jaxon `dmvcNc0VdLKW3WEZBKJc`, eleven_v4, 1 take); word timings via `creative_transcribe_audio`. Add the voice with `vidiq_compose` (one video scene + `voiceover.audioUrl` = the ElevenLabs preview_url, captions none). The sandbox cannot download ElevenLabs or vidIQ files; do not try to work around the network allowlist.
5. Import the compose videoUrl with `vidiq_video_upload`, draft with `vidiq_social_post_draft_create`, publish.

## Style
- Vantrell: light theme (bg #F6F5F1, ink #121214, red #D6332B), Inter, max 30 s, ends on "vantrell.app". Message: "Know your max loss before the open."
- RareBull: 1987 Wall Street pixel style, pixel bull in a suit, green candle, English.
