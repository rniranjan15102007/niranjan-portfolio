# Niranjan's portfolio

[Open the live portfolio](https://niranjan-codes-and-cuts.netlify.app/)

A responsive site for vibe coding and freelance CapCut editing. Move the pointer over the mascot or swipe across it to change the viewing angle. The footer includes a motion toggle. Visitors who prefer reduced motion start with animations paused.

## Preview locally

Run this command from the repository root and open [localhost on port 3000](http://localhost:3000).

```sh
python3 -m http.server 3000 --directory public
```

The website uses plain HTML, CSS and JavaScript. The publish directory already contains the fonts, media and artwork. The contact form requires Netlify Forms and will not submit to the local Python server.

## Change the content

- Edit the introduction, service descriptions, portfolio captions and biography in `public/index.html`.
- Edit the matching project descriptions in the `content` object in `public/script.js`. Pocket Beats uses Web Audio and Chroma uses the Clipboard API.
- The two short videos and the showreel are illustrative concepts created for this site with FFmpeg, still photographs and a synthesized soundtrack. To feature personal CapCut exports, replace `escape.mp4`, `afterhours.mp4` and `reel.mp4` and the corresponding WebP posters in `public/media/`. Use H.264 video and AAC audio in a 16:9 frame. Update the durations and titles in the gallery.
- Edit the palette and typography in `public/style.css`. The wordmark icon is `public/mark.svg`.

## Hosting and contact

Netlify publishes `public/` using the settings in `netlify.toml`. This site was deployed directly. Changes committed to GitHub require another deploy until continuous deployment is set up.

In the [Netlify project](https://app.netlify.com/projects/niranjan-codes-and-cuts), open **Forms** and select **contact** to read inquiries. Form detection must stay on. You can configure email alerts in the project’s form submission notifications.

## Artwork

The original mascot and props are modeled in `tools/mascot.py`. The browser loads 25 optimized WebP angles from `public/media/turn/`. Blender is only needed to change the models. These optional commands generate new transparent PNGs with Blender 4.3 on Linux or macOS.

```sh
START=0 END=25 SIZE=840 SAMPLES=32 blender -b -P tools/mascot.py
for part in clapper play code
do
  MODE="$part" SIZE=400 SAMPLES=32 blender -b -P tools/mascot.py
done
```

Denoise and export the images in `render/` to WebP, retaining transparency and the original base names. The shipped renders were denoised with Intel Open Image Denoise and color graded.

## Credits

The local Archivo, Caveat and DM Sans font files are distributed with their licenses in `public/fonts/`. The concept films use photography from [Unsplash](https://unsplash.com/license).

- Off Grid uses [a mountain road](https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05), [forest](https://images.unsplash.com/photo-1441974231531-c6227db76b6e), [hikers](https://images.unsplash.com/photo-1551632811-561732d1e306), [mountains](https://images.unsplash.com/photo-1464822759023-fed622ff2c3b), [sunrise](https://images.unsplash.com/photo-1470252649378-9c29740c9fa8) and [lake](https://images.unsplash.com/photo-1470770841072-f978cf4d019e) photographs.
- Night Shift uses [a neon crossing](https://images.unsplash.com/photo-1542051841857-5f90071e7989), [tower](https://images.unsplash.com/photo-1536098561742-ca998e48cbcc), [night street](https://images.unsplash.com/photo-1519608487953-e999c86e7455) and [city avenue](https://images.unsplash.com/photo-1519501025264-65ba15a82390) photographs.
