# Generating and verifying display tests

[Artist guide and test downloads](../README.md)

## Run the generator

The source of the HQ edition is [generate.py](generate.py). It draws the complete chart and synthesizes both channels from scratch. No previous video, downloaded audio or BrightAuthor installation is needed. The Python program runs on a computer. Only the video and BrightScript file go on the card.

Use Python 3 with Pillow and NumPy, plus FFmpeg with libx265 and AAC on PATH. The test build used Pillow 11.1.0, NumPy 2.2.4 and FFmpeg 8.0.1. Start at the repository root in a Python environment. Install the dependencies, then choose the commands you need.

```sh
cd generators
python3 -m pip install -r requirements.txt
python3 generate.py 3024x1964 --still
python3 generate.py 3024x1964
python3 generate.py all
python3 verify.py
```

Choose one of the commands above for a still, one video or the full set. Run verify.py separately. With no arguments the default is 2560x1600. Each render overwrites the selected video in videos/ and its PNG in references/. The still option writes only the reference and, for 2560x1600, the preview. The verifier requires FFprobe and FFmpeg. It decodes every MP4 present, checks timing, raster and channel order, measures tone frequencies and compares frame 615 luma against the native PNG. Check the inventory against the table in the artist guide as well. Use [verify.py](verify.py) without Python optimization flags because checks use assertions. To verify the original distribution before regenerating files, run `(cd .. && shasum -a 256 -c SHA256SUMS)` from this folder. Save any local edits first. On macOS it uses Menlo Bold. For other platforms set AV_FONT to a bold monospaced TrueType font path or install DejaVu Sans Mono Bold. Font metrics, rendering libraries and encoders can vary. The goal is repeatable geometry and timing, not identical file hashes.

**Changing the design.** Edit the static drawing code for the chart, `second()` for channel and frequency indicators, `frames()` for motion and timing, `audio()` for the stereo signal and `render()` for compression. The FORMATS list supplies the available sizes. Run `python3 generate.py --help` for the list. The header uses the reduced integer ratio, with 16:10 kept in its customary form. The 3024 × 1964 raster reduces to 756:491. Output paths are relative to the repository root regardless of the working directory. The original 2560 × 1600 video has implicit square pixels. New renders explicitly set SAR to 1:1. For a new size, check its aspect mapping, edge labels and geometry with --still before encoding.

## Compression and troubleshooting

Draw each release from the generator. Rescaling an existing video can blur single-pixel targets and bake earlier compression artifacts into the next encode.

The HQ edition draws once on a native RGB canvas. It computes the circle contours analytically using distance to the circumference. Each contour is approximately two pixels wide with fractional coverage at its edges. No antialiasing is applied to the pixel grids or perimeter. The MP4 uses HEVC Main (hvc1), 8-bit 4:2:0, limited-range BT.709, libx265 veryfast, constant QP 2, I/P and P/B ratios of 1, maximum GOP 240 and scene-cut detection off. AAC-LC stereo uses a 256 kb/s target. This is a low-quantization, lossy playback copy. CRF and QP are different controls. Mostly static test patterns can compress efficiently even at high quality.

The original 2560 × 1600 HQ video rate was 1.42 Mb/s. In frame 615 the mean absolute luma error was 0.105 levels on the orbit and 0.027 on the small circle. The 99th percentile was 1 level for each circle. To repeat the measurement, convert the RGB reference to limited-range BT.709 YUV420p with FFmpeg. Compare its 8-bit Y plane to the decoded Y plane. Use pixels whose radial distance differs from the radius by less than 3 px. The circles are (1280,914), radius 270 and (2024,706), radius 75. This single-frame check does not measure output scaling or motion.

Compare [the original reference](../references/2560x1600.png) with decoded frame 615 (zero-based, 10.25 s) at 100% on the same display. The reference is the lossless RGB frame before YUV conversion, chroma subsampling and compression. The smaller preview is for navigation only. Extract the matching frame with:

```sh
ffmpeg -i ../videos/BrightSign_AV_Test_24s_2560x1600_60p_HQ.mp4 -vf "select=eq(n\,615)" -frames:v 1 decoded.png
```

If both images show the same issue at 1:1, inspect the drawing first. If only the decoded image shows it, examine conversion and encoding. If both look clean on the computer, compare the player's HDMI mode, cropping, display scaling and sharpening. A 16:9 screen cannot show this entire 16:10 frame at full width without cropping or changing the geometry.

## Rebuild the clip

These are design instructions for a new render. Coordinates are in the 2560 × 1600 source, measured rightward and downward from the upper left. Layout coordinates are approximate unless a formula is given. Treat RGB values as design targets before video encoding. This is a visual test, not a certified calibration signal.

### Canvas and static targets

1. Use square pixels, progressive scan and a dark charcoal background (#202126). Use near-white text (#F5F6FA), grey secondary marks (#A5B1BF), yellow edge accents (#FFE928) and bright yellow (#FFFF00) for motion and active audio. Use a bold monospaced face such as Menlo for scales and counters and headings. Keep every label in English.
2. Keep the main chart in the central 75% of each dimension. Center the resolution, frame rate and aspect ratio above a smaller line with codec, duration, audio format and sample rate. The outer margin is reserved for clipping diagnostics.
3. Across x ≈ 410–2150, draw a horizontal black-to-white linear RGB ramp at y ≈ 372–454. Below it, at y ≈ 474–556, place eight equal bars in this order: white, yellow, cyan, green, magenta, red, blue, black. Use full primary values before encoding. Inspect the ramp for banding and the bars for channel errors.
4. On the left place four 180 × 180 checkerboards with origins at x = 410 and 662, y = 632 and 908. In reading order use square widths of 1, 2, 4 and 8 source pixels. For local coordinates u and v, alternate black and white using `(floor(u/s) + floor(v/s)) mod 2`. Label each cell size. Draw these targets directly at final resolution after scaling the layout.
5. On the right draw an outlined square and circle with matching extents of about 150 pixels. Below them put two rows of eight labelled neutral steps. Use equal R, G and B values of 0, 8, 16, 24, 32, 40, 48, 56 and then 200, 208, 216, 224, 232, 240, 248, 255. Check for crushed shadows, clipped highlights and geometric distortion.

### Edge targets

- Draw a continuous one-source-pixel near-white perimeter (#F5F6FA, RGB 245/246/250) at x = 0 and W−1 and y = 0 and H−1, over the charcoal background (#202126). It marks the outermost image samples and stays visible against dark bezels or letterbox bars. Draw it last, with no inset or smoothing. A missing side suggests cropping or resampling. The thicker corner strokes and yellow inward joints are separate aids. Mirror a 350 × 280 corner frame into all four corners. Put TOP LEFT, TOP RIGHT, BOTTOM LEFT and BOTTOM RIGHT near the inward corners, upright. Highlight the inward joint in yellow. Nest small L marks at offsets of 50, 100, 150 and 200 pixels.
- From each corner measure inwards along both axes. Put the horizontal scale 298 rows from the edge and the vertical scale 363 columns from the edge. Mark every 5 px, lengthen every 10 px, highlight and number every 50 px. Cover 350 px horizontally and 270 px vertically. Mirror positions, never the text.
- At each edge use six thresholds. For left/right use `round(width × percent / 100)`; for top/bottom use the height instead. Reflect offsets from the last pixel on the opposite edge. Draw a five-pixel bright cap extending inward from that point, then a muted bar to a common baseline. Keep the label inward of the baseline. Highlight 3% and 10% in yellow.

| Threshold | Left or right (px) | Top or bottom (px) |
| --- | ---: | ---: |
| 1% | 26 | 16 |
| 2% | 51 | 32 |
| 3% | 77 | 48 |
| 5% | 128 | 80 |
| 7.5% | 192 | 120 |
| 10% | 256 | 160 |

Center the top and bottom groups around x = 1280 with 150 px spacing. The baseline is 169 px inward and labels are at 192 px. Center the side groups around y = 800 with 110 px spacing, baseline at 270 px and labels at 331 px. Order thresholds left to right or top to bottom.

### Motion, clock and audio

For integer frame rate F, render frames n = 0 through 24F − 1. Use time t = n/F. Never append a duplicate first frame.

- Draw thin crosshairs and an orbit centered near (1280, 914), radius 270 px. A yellow square about 52 px wide follows `(cx + r cos(2πt/4), cy + r sin(2πt/4))`. It starts at the right and travels clockwise. One revolution takes four seconds. Its position is independent of audio direction.
- Above the audio indicators show elapsed whole seconds and frame index `n mod F` on the left and total duration on the right. Fill the track by `(n + 1)/(24F)`. Mark every second and emphasize multiples of four.
- Set orbit index k = floor(t/4). The tone frequency is `200 × 2^k` Hz. Center the value above six segments and highlight segment k, counting from zero. Keep LEFT and RIGHT equally distant from center. Active labels use dark text on yellow. Inactive ones use grey text on charcoal. Both grey means silence.
- Generate stereo at 48,000 samples/s. Repeat channel gains (1,0), (0,1), (1,1), (0,0) for one second each. For local time u within a second use a sine wave of peak amplitude 0.08 per active channel. Leave 45 ms quiet at either end. Apply 18 ms fades using `sin²(π/2 × clamp(min(u−0.045, 0.955−u)/0.018, 0, 1))`. Use the same phase on both channels. Encode as AAC stereo at 256 kb/s. Regenerate the samples directly from the timing formula for each new build.

### Adapt and verify

For a different canvas, redraw from these rules. Map horizontal and vertical positions independently using W/2560 and H/1600. Use the smaller scale for square and circular targets, glyphs and the orbit radius. The heading reflects the raster and aspect ratio. Tick spacing remains five pixels, with major labels every 50 pixels except at widths of 3000 pixels or more where labels are 100 pixels apart. Cap thickness scales with the smaller factor. The numeric table above applies only to the 2560 × 1600 reference. Re-anchor all edge groups to the new borders. Recompute percentages, adjust ruler lengths to fit and keep tick distances in actual source pixels. Rebuild checkerboards and perimeter at native sampling. Check that the labels still fit after a simulated crop. Use a time base derived from the requested frame rate. For fractional rates, explicitly choose a frame-aligned loop duration and recalculate audio timing before rendering.

Before release, verify dimensions, frame count, stream durations and channel order. Inspect the first and last frames, every one-second transition, all four edges and a simulated crop. Check a real display at native timing and again with scaling. Record player model, OS, display, output mode and measured loss per edge. A new encode needs a fresh hardware loop test.


## Measure crop on each edge

Read the **bright end** of each bar, not its grey body or the printed number. Start at 1% and find the first intact bright end. If 2% is missing and 3% survives, the loss on that edge is roughly 2–3%. A partially cut cap means the crop is close to its threshold. If all caps disappear, use the corner rulers. Record left, right, top and bottom separately.

The percentages refer to the full source width or height **per edge**. A 3% loss at each side removes about 6% of the width. The corner rulers measure source pixels. Compare both ends of a ruler axis with the corresponding mid-edge reading to detect asymmetric cropping or projection misalignment. Scaling and compression limit precision.

**Example from a 16:9 TV.** Filling a 16:9 frame with a 2560 × 1600 source keeps 2560 × 1440 and removes 80 rows at each end. If a TV then hides 3% per edge, the expected loss is about 77 columns per side and 123 rows at top and bottom. That is about 3% horizontally and 7.7% vertically in the original file. This is a plausible explanation for the observed crop, not a measured TV setting. Compare FillScreenAndCentered with LetterboxedAndCentered and check the display's overscan control before attributing the loss to one device.

