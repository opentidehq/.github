# README pictures

Every repository's README opens with a banner from here. The text is drawn as outlines and the motion is CSS inside the SVG, so they look the same on GitHub, PyPI, npm and crates.io, on light pages and dark ones.

| File | Used by |
| --- | --- |
| `<repository>.svg` | That repository's banner; `profile.svg` is the organization's |
| `terminal.svg` | opentide and the profile: a real run of `opentide validate --strict` |
| `chain.svg` | opentide, the specifications and the profile: a threat, its objective and its rule |
| `platforms/<platform>.svg` | opentide: one tile for each platform's page. The marks belong to their owners |

To change one, edit the script and draw them again, with the other repositories cloned beside this one:

```bash
pip install fonttools brotli
python3 assets/readme/banners.py --fonts ../explorer/lib/fonts
python3 assets/readme/pictures.py --fonts ../explorer/lib/fonts --icons ../website/public/icons/platforms
```

The VS Code Marketplace refuses SVG, so the extension keeps a PNG of its banner in its own `docs/images/`.
