# Display AV Test

This toolkit helps artists test the picture and sound of a video installation in the space where the work will be shown. It also includes an optional way to start a video automatically and play it in a continuous loop.

A television can crop the edges of a composition. A projector can stretch a circle into an oval. A sound system can reverse the left and right channels. A test with a known picture and sound sequence makes these changes easier to spot before you decide whether to adjust the equipment or edit the artwork.

## Audio and video tests

Each test comes in two forms. Use either one on its own or compare them on the same screen.

- **The still image (PNG)** shows the full frame, fine detail, geometry, colour and grey levels.
- **The video (MP4)** adds motion and stereo sound. A yellow square travels around a circle while the speaker labels show where each tone should be heard. The sequence repeats every 24 seconds when the player is set to loop.

Use any computer, media player or display that supports the selected file. Test with the same screen, cables and speakers you plan to use for the work.

![Test pattern with corner rulers, colour bars, an orbit and stereo indicators](references/preview.png)

## Test library

Choose the row that matches the native resolution of your screen or projector. Open the full-size file for detail checks. The preview above is scaled down.

| Format | Aspect ratio | Video (MP4) | Still image (PNG) |
| --- | --- | --- | --- |
| Full HD | 16:9 | [1920 × 1080](videos/BrightSign_AV_Test_24s_1920x1080_60p_HQ.mp4) | [PNG](references/1920x1080.png) |
| 4K UHD | 16:9 | [3840 × 2160](videos/BrightSign_AV_Test_24s_3840x2160_60p_HQ.mp4) | [PNG](references/3840x2160.png) |
| XGA | 4:3 | [1024 × 768](videos/BrightSign_AV_Test_24s_1024x768_60p_HQ.mp4) | [PNG](references/1024x768.png) |
| SVGA | 4:3 | [800 × 600](videos/BrightSign_AV_Test_24s_800x600_60p_HQ.mp4) | [PNG](references/800x600.png) |
| WXGA | 16:10 | [1280 × 800](videos/BrightSign_AV_Test_24s_1280x800_60p_HQ.mp4) | [PNG](references/1280x800.png) |
| WXGA+ | 16:10 | [1440 × 900](videos/BrightSign_AV_Test_24s_1440x900_60p_HQ.mp4) | [PNG](references/1440x900.png) |
| WSXGA+ | 16:10 | [1680 × 1050](videos/BrightSign_AV_Test_24s_1680x1050_60p_HQ.mp4) | [PNG](references/1680x1050.png) |
| WUXGA | 16:10 | [1920 × 1200](videos/BrightSign_AV_Test_24s_1920x1200_60p_HQ.mp4) | [PNG](references/1920x1200.png) |
| WQXGA | 16:10 | [2560 × 1600](videos/BrightSign_AV_Test_24s_2560x1600_60p_HQ.mp4) | [PNG](references/2560x1600.png) |
| MacBook Pro 14-inch (2021) | 756:491 | [3024 × 1964](videos/BrightSign_AV_Test_24s_3024x1964_60p_HQ.mp4) | [PNG](references/3024x1964.png) |

All videos use square pixels, 60 progressive frames per second, HEVC video and 48 kHz AAC stereo. Each PNG matches the source image at 10 seconds and 15 frames in the corresponding video.

## A first check

1. **Picture.** Display the PNG. Look for an unbroken white border, four complete corners and a round circle.
2. **Sound.** Start at low volume and play the MP4. Each yellow label marks an active speaker. Listen for one second each of **left, right, both, silence**. Each lap doubles the frequency, from 200 Hz to 6400 Hz.
3. **Motion.** Set the video to repeat. Watch the square through six laps and across the return to zero. It should keep moving smoothly.
4. **Artwork.** Play your video on the same equipment. Check the composition and listen across the loop point. The test ends in silence, so it cannot reveal a gap in continuous sound.

## Reading the pattern in detail

### Framing and crop

Some screens enlarge the picture until its edges fall outside the visible area. This is called **overscan**. A player can also crop the picture to fill a screen with different proportions.

The corner rulers measure the loss in source pixels. Each small tick represents five pixels. The bars along the middle of each edge show the loss as a percentage of the full width or height. Read the bright tip of each bar. If the 2% tip is missing and the 3% tip remains, roughly 2–3% is missing on that edge.

If the same edge is missing from both files, check the display’s zoom and overscan settings. If only the video is cropped, try the player’s fit mode instead of fill. Black bars may be necessary to preserve the entire composition. If the tests fit but the artwork is cropped, check the video’s proportions and export settings before changing the master.

### Detail and tone

The checkerboards use cells of 1, 2, 4 and 8 pixels. Even slight resizing can turn the finest pattern grey or make it shimmer. Compare the PNG with the video paused at `10s 15f`. For this check, one image pixel should map to one physical screen pixel. Full-screen playback alone does not guarantee that match.

Look for abrupt bands in the grey ramp. The numbered patches show whether dark tones merge into black or bright tones disappear into white.

## Optional playback on BrightSign

BrightSign is a family of dedicated media players that can play video from a microSD card. For installations that loop a single video, the included [startup script](autorun.brs) starts playback when you switch on the player and loops the video.

The script lets you prepare the installation yourself without creating a project in BrightAuthor, the software used to build and publish BrightSign presentations. You can change the video by replacing one file on the card. Playback works offline.

### Set up the card

1. Turn off the player and set its original card aside. Use a spare, empty microSD card formatted as **exFAT**.
2. Copy [autorun.brs](autorun.brs) and one [test video](#test-library) to the top level of the card. Rename the copied video to `video.mp4`.
3. Eject the card, insert it into the player and switch on. Check the picture, sound and at least one restart of the loop.
4. Turn off the player and return the card to your computer. Replace the test with a compatible copy of your video named `video.mp4`. Leave `autorun.brs` in place.
5. Start the player again. Confirm that your video starts on its own and that the loop works as intended.

You can keep several tests on the card. Only the file named `video.mp4` plays by default. Restore its descriptive name before selecting another file.

### Adjust playback

The defaults play the video full screen and send audio to both HDMI and the analog jack where available. To change them, open `autorun.brs` in a plain text editor and edit the settings at the top.

| Setting | Default | Effect |
| --- | --- | --- |
| `movie` | SD:/video.mp4 | Exact path to the active video |
| repeatVideo | true | Native AlwaysLoop attempts a seamless join. Set false to play once and wait for a reboot. |
| viewMode | FillScreenAndCentered | Fills the screen and may crop. Use LetterboxedAndCentered to preserve all edges on a different aspect ratio. |
| audioRoute | both | Select both, hdmi, analog or mute. These are physical outputs, separate from the stereo channel test. |
| volumePercent | 100 | Player volume from 0 to 100 |
| retryMs | 3000 | Recovery delay on playback failure or unexpected end |

The script leaves the HDMI output resolution and refresh rate unchanged. Seamless playback depends on the player, firmware and video encoding.

**Tested configuration.** BrightSign HD1025 running BrightSignOS 10.0.39, with local looping and simultaneous HDMI and analog audio.

## Generating new tests

The [generator guide](generators/README.md) covers the design of the patterns, audio timing, encoding and verification. The Python tools are only needed to rebuild or verify the files.
