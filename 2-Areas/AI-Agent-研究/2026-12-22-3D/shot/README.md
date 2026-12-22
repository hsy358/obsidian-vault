# Your first vork scene

Edit scene.json, then render again.

```sh
npx vork render scene.json --out render.png
npx vork help
```

Shape/revolve examples: `npx vork help geometry`. Sun angular size: `npx vork help lights`. Tone curve, grain and movies: `npx vork help render`.

Open render.png. Try changing the colours, camera target or light positions.
The default `std/final` profile is warmed by setup; use `--profile std/previs` for quicker previews. For interiors and full bounce lighting, use `--profile std/path --set samples=64` to start; raise samples for delivery. See `npx vork help profiles` for the speed/quality table. No fetched assets are needed.
