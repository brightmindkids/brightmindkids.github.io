# Daily manners Shorts (Velvet Voice YouTube channel)

Made by a Claude scheduled task once a day, no manual steps:

1. Claude writes `story.json` following `STORY_GUIDE.md` (checks `log.json` so no topic repeats).
2. `python3 tools/shorts/render.py story.json <slug>.mp4` draws the scenes (`kit.py`), voices every line
   with the free Kokoro voice, adds captions, a generated music bed and the "Say it with me!" end card.
3. `bash tools/shorts/drop_video.sh <slug>.mp4` puts the video on the `shorts-drop` branch (one file,
   replaced every day) and prints its public link.
4. vidIQ imports that link and publishes it to YouTube as a public Short.
5. The run appends the story to `log.json`.

Style (since 2026-12-22): storybook look with big heads and shiny eyes, rounded shading, soft-focus living backgrounds
(drifting clouds, sun, birds, butterflies, swaying trees, steam, twinkling stars, scenery past the bus windows),
camera push-in/pan, circle transitions, and characters who walk in, breathe and look around.
