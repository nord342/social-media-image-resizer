# social-media-image-resizer

Instantly resize any image for every major social media platform — in one command.

No subscriptions. No watermarks. No uploading your photos to someone else's server. Just a single Python script and one dependency.

```bash
python3 resize.py --image photo.jpg
```

Outputs a correctly-sized version for every Instagram, LinkedIn, Twitter/X, YouTube, TikTok, Facebook, Pinterest, and Snapchat format — ready to upload.

---

## The problem it solves

You take one great photo. Then you spend 20 minutes in Canva manually resizing it to 15 different dimensions because every platform wants something different:

- Instagram wants 1080×1080 for feed, 1080×1350 for portrait, 1080×1920 for stories
- LinkedIn wants 1200×627 for posts, 1584×396 for banners
- YouTube wants 1280×720 for thumbnails, 2560×1440 for channel art
- Twitter/X wants 1200×675 for posts, 1500×500 for headers
- And so on

This script does all of it at once in seconds.

---

## Features

- **7 platforms, 27 sizes** — all official recommended dimensions, kept up to date
- **Smart centre-crop** — scales and crops to fill each frame exactly; no black bars, no stretching, no distortion
- **Single image or batch folder** — resize one photo or an entire folder at once
- **Filter by platform** — only want Instagram and LinkedIn? Use `--platform instagram linkedin`
- **High quality output** — JPEG at 95 quality (near-lossless) with optimisation
- **One dependency** — just [Pillow](https://pillow.readthedocs.io/), the standard Python image library
- **Works offline** — nothing is uploaded anywhere

---

## Supported platforms & sizes

| Platform | Format | Size |
|---|---|---|
| **Instagram** | Square post | 1080 × 1080 |
| | Portrait post | 1080 × 1350 |
| | Landscape post | 1080 × 566 |
| | Story / Reel | 1080 × 1920 |
| **Twitter / X** | Post | 1200 × 675 |
| | Header | 1500 × 500 |
| | Profile picture | 400 × 400 |
| **LinkedIn** | Post | 1200 × 627 |
| | Profile banner | 1584 × 396 |
| | Profile picture | 400 × 400 |
| | Company cover | 1128 × 191 |
| **Facebook** | Post | 1200 × 630 |
| | Cover photo | 820 × 312 |
| | Story | 1080 × 1920 |
| | Profile picture | 170 × 170 |
| | Event cover | 1920 × 1005 |
| **YouTube** | Thumbnail | 1280 × 720 |
| | Channel banner | 2560 × 1440 |
| | Profile picture | 800 × 800 |
| **TikTok** | Profile picture | 200 × 200 |
| | Video cover | 1080 × 1920 |
| **Pinterest** | Standard pin | 1000 × 1500 |
| | Square pin | 1000 × 1000 |
| | Board cover | 800 × 800 |
| **Snapchat** | Story | 1080 × 1920 |
| | Ad | 1080 × 1920 |

Run `python3 resize.py --list` to see all sizes in your terminal at any time.

---

## Install

```bash
pip install Pillow
```

That's the only dependency. Python 3.8+ required.

---

## Usage

### Resize one image for all platforms
```bash
python3 resize.py --image photo.jpg
```
Outputs to a `resized/` folder next to your image.

---

### Resize for specific platforms only
```bash
python3 resize.py --image photo.jpg --platform instagram linkedin
```

---

### Resize an entire folder of images
```bash
python3 resize.py --source ./photos
```
Every image in the folder gets resized for all platforms. Output goes to `./photos/resized/`.

---

### Specify a custom output folder
```bash
python3 resize.py --image photo.jpg --output ~/Desktop/resized
```

---

### Combine options
```bash
python3 resize.py \
  --source ./product-shots \
  --platform instagram twitter linkedin \
  --output ./ready-to-post
```

---

### List all supported sizes
```bash
python3 resize.py --list
```

---

## Example output

**Input:** `beach.jpg`

**After running** `python3 resize.py --image beach.jpg --platform instagram twitter`:

```
resized/
  beach_instagram_square.jpg        1080 × 1080
  beach_instagram_portrait.jpg      1080 × 1350
  beach_instagram_landscape.jpg     1080 × 566
  beach_instagram_story.jpg         1080 × 1920
  beach_twitter_post.jpg            1200 × 675
  beach_twitter_header.jpg          1500 × 500
  beach_twitter_profile.jpg          400 × 400
```

**Terminal output:**
```
Images     : 1
Platforms  : instagram, twitter
Sizes each : 7
Output     : /Users/you/photos/resized

[1/1] beach.jpg
           7 files written

==================================================
Done.  7 images written to: /Users/you/photos/resized
```

---

## All flags

| Flag | Short | Default | Description |
|---|---|---|---|
| `--image` | `-i` | — | Single image file to resize |
| `--source` | `-s` | — | Folder of images to batch-resize |
| `--output` | `-o` | `resized/` next to input | Output folder |
| `--platform` | `-p` | all platforms | One or more platforms to target |
| `--list` | `-l` | — | Print all platforms and sizes, then exit |

`--image` and `--source` are mutually exclusive — use one or the other.

---

## How the cropping works

Each platform's format has a specific aspect ratio. Rather than distorting your image or adding black bars, the script:

1. Scales your image up or down so it **fills** the target dimensions
2. **Centre-crops** the overflow

This means the centre of your image is always preserved — ideal for portraits, product shots, and landscapes. If your subject is off-centre, consider cropping your source image first.

---

## Tips

- **Start with the largest image you have** — the script only scales up if needed; starting big keeps quality high
- **PNG input → JPEG output** — all outputs are JPEG at quality 95. If you need PNG output, open an issue
- **Batch processing** — use `--source` to process a whole shoot at once; with 50 photos × 27 sizes you get 1,350 ready-to-upload files in under a minute
- **Combine with a scheduler** — point it at a watch folder and auto-resize on new files

---

## License

[MIT](LICENSE) — free to use, modify, and distribute.

---

## Contributing

Issues and PRs welcome. If a platform has updated its recommended dimensions, or you want a new platform added, open an issue or PR.
