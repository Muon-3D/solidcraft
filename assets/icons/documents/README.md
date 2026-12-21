# Muon CAD document icons

The icons a file manager shows for the linked design files: Muon CAD Part (`.scprt`), Assembly
(`.scasm`), Drawing (`.scdwg`) and Drawing Template (`.scdwgt`). `.sc` designs keep the app icon.

The four icons share a folded page. A solid, a pair of solids, dimension lines
and a template grid distinguish the file types. They use the Muon brand teal and
dark background in a fixed palette for system file managers.

- `source/*.svg`: the masters (64 unit grid, the UI icons' outline weight).
- `linux/exports/hicolor/<size>/mimetypes/io.tangencylabs.solidcraft.<kind>.png`: Linux, FreeBSD,
  Nix, the Flatpak and the Snap, named in `assets/platforms/linux/io.tangencylabs.solidcraft.mime.xml`.
- `windows/exports/<kind>.ico`: the MSI installs them in `icons\` and the file types' ProgIds show them.
- `macos/exports/<kind>.icns`: the app bundle's `Resources`, named in `Info.plist`.

After editing a master, regenerate every export together and commit them with it:

```sh
cargo xtask document-icons
```

## Licence

The Muon CAD document masters and exports are MIT OR Apache-2.0.
`ATTRIBUTION.md` records their provenance.
