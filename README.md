# OpenPoses Editor

A powerful, multi-person pose editor for creating and editing OpenPose skeleton keypoints. Perfect for generating pose data for AI training, animation rigging, or pose reference creation. All processing stays local on your computer—no uploads, no cloud dependencies.

## Gallery

### Multi-Person Editing with Background
Edit multiple people simultaneously with colored skeletons overlaid on background photos. Each person can be positioned, hidden, locked, or duplicated independently.

![Multi-person pose editing](screenshot-multi-person.png)

### Basic Interface
4-person pose setup with face expression editor panel. Shows the main canvas and people management controls on the right side.

![Basic interface overview](screenshot.png)

### Hand Pose Editor
Detailed hand editing with 28+ hand poses including Basic poses, Gestures, and Emotional expressions. Drag fingertips to adjust finger curl and straightness.

![Hand pose editor](screenshot-hands.png)

### Face Expression Editor
39 facial expressions with preset categories (Neutral, Happy, Angry, Sad, Surprised, etc.). Live preview shows real-time face adjustments.

![Face expression editor](screenshot-expressions.png)

## Start

- **Recommended:** double-click `start.command`. It opens the editor in your browser and lets the app save into this folder.
- **Chrome or Edge, without start.command:** you can open `index.html` directly. A yellow bar appears at the top; press **Choose app folder…**, pick this folder once, and the app saves into `projects/`, `exports/` and `backgrounds/` from then on (the browser remembers the folder; it may ask you to press "Reconnect folder" after a restart).
- **Otherwise:** if the yellow bar says "Not saving into the app folder", "Save project" and the PNG buttons put files in your browser's **Downloads** folder, not here. A pop-up message tells you where each file went.

## Files and folders

| Path | What it is |
|---|---|
| `index.html` | The whole app |
| `server.py` | Small helper that serves the app on 127.0.0.1 and writes the files below (Python 3, standard library only) |
| `start.command` | Double-click launcher |
| `projects/` | Saved projects (`.json`). `_autosave.json` is restored when you start again |
| `exports/` | Exported PNG pose maps |
| `backgrounds/` | Background photos you loaded |

## Saving and exporting

Everything is in the **Save & export** card (and the top bar):

- **Project:** *Save project* (overwrites `projects/<name>.json`), *Save a copy* (new file with date and time), *Download project file* (always to Downloads), *include photo in file* (puts the background photo inside the file). A project stores people, names, colors, fades, skeleton types, face and hand settings, canvas, photo, all screen and export settings, and which person was selected.
- **Image:** the *PNG: on photo…*, *PNG: on black…* and *Save image…* buttons open a window with a **live preview of exactly what will be saved**. It starts as *Same as the editor* (photo, your colors, names, enlarged faces/hands). Switch off anything you don't want: background (photo / black / transparent), photo visibility, *My selected colors* vs *Standard OpenPose colors*, *Show names (Person 1, …)*, enlarged faces & hands, and which people are in the image and whose name is shown. *Plain pose map for AI* sets black, standard colors, no names in one click.
- **Other buttons:** *Save OpenPose JSON* (standard keypoints in pixel coordinates) and *Save everything* (project + PNG + JSON, using the options chosen in the image window).
- Exports are never overwritten: each gets a date and time in its name.

## Skeleton types (per person)

1. **Body only** — 18 OpenPose points.
2. **Body + hands + face** — adds 21-point hands and a 70-point face.
3. **Face expression editor** — like 2, but the face and the hands are edited with simple controls:
   - **Face:** sliders for head turn, nod, tilt, mouth, eyes, gaze and brows, expression presets and a close-up preview.
   - **Hands:** pick the hand (image left / image right), then use hand poses (Fist, Point, Peace, Thumbs up, OK, Rock, Pinch, Claw, ...) or sliders for each finger's curl, fingers apart, thumb, wrist bend, palm turn and size. You can also drag a **fingertip** on the canvas to curl or straighten that finger. Hands follow the forearm when you move the elbow or wrist. "Copy to other hand" mirrors one hand onto the other.
   - **Presets:** 39 face expressions (Happy, Angry & disgust, Fear & shock, Sad & hurt, Cool & thinking), 28 hand poses (Basic, Gestures, Emotional) and 19 emotional body poses in the Pose menu.
   - **Emotion button:** pick one of 21 emotions (Joy, Rage, Fear, Sadness, Shyness, Pride, ...) and press "Apply emotion" to set the body pose, face, both hands and head angle in one go. Everything stays editable afterwards.
   - On screen, the face and hands of type-3 people are drawn enlarged (Face zoom / Hand zoom). This is only a view; the exported PNG uses the normal OpenPose size.

## Notes

- Fade lowers one person's opacity in the editor and in the exported PNG (a fainter skeleton gives a weaker pose hint).
- Standard OpenPose colors are used for export unless you tick "Export with my colors".
