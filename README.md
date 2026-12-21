# Muon CAD

Muon CAD is a browser-based parametric CAD application built on SolidCraft.

Build the web app with Rust and Trunk:

```sh
cd apps/solidcraft-web
trunk build --release --public-url ./
```

Serve `dist/web` from the repository root over localhost. Append `?sample` to
open an example part, or use `?webgl` to select WebGL2.

## Features

- **Part modelling:** constrained sketches, extrude, revolve, sweep, loft, fillet, shell, holes, threads and patterns on an editable timeline, driven by parameters.
- **Surfaces:** lofts, boundaries, patches, blends, trim, stitch and thicken, plus freeform Forms.
- **Sheet metal:** flanges, hems, tabs, unfold and refold, flat patterns to DXF.
- **Plastic parts:** bosses, lips and snap fits.
- **Weldments:** frame members from a profile library, gussets, end caps, copes and welds.
- **Assemblies:** joints, gears and cams, motion studies, interference checks, exploded views and a bill of materials.
- **Drawings:** views, sections, dimensions, balloons and title blocks, out to PDF, SVG, PNG or DXF.
- **Files:** STEP, IGES, 3MF, STL, OBJ, glTF and OpenUSD in and out; FreeCAD and Rhino files in; URDF out for robotics.
- **3D printing:** Send to Slicer in one click.
- **Rendering:** product images with materials, studio lights and HDR environments.
- **AI agents:** a built-in MCP server and an Agent chat panel for the agent or model you choose.
- **Plugins:** add commands, importers and themes, sandboxed in WebAssembly.
- **Scripting:** every action is a command you can script from the CLI or Python.

## For developers

- **Build:** install Rust and run `cargo run --release -p solidcraft`. More in [docs/building.md](docs/building.md).
- **Docs:** the user and developer guide is at [docs.solidcraft.io](https://docs.solidcraft.io/); every command is listed in [docs/features.md](docs/features.md).
- **Agents and MCP:** [docs/mcp.md](docs/mcp.md). Plugins: [docs/plugin-runtime.md](docs/plugin-runtime.md).
- **Contributing:** see [CONTRIBUTING.md](CONTRIBUTING.md); open work is in [GitHub issues](https://github.com/tangency-labs/solidcraft/issues).

## Disclaimer

Provided as is, without warranty, liability or indemnity: read [DISCLAIMER.md](DISCLAIMER.md).

## Licence

MIT OR Apache-2.0, at your option ([LICENSE-MIT](LICENSE-MIT), [LICENSE-APACHE](LICENSE-APACHE)).
The [licence audit](docs/LICENSE-AUDIT.md) lists the artwork replaced for Muon CAD.
[ATTRIBUTION.md](ATTRIBUTION.md) records the licence for each asset file.

The upstream SolidCraft project is independent and not affiliated with, sponsored by or endorsed by any other CAD vendor.
Other product names are trademarks of their respective owners, named only to describe compatibility
(see [NOTICE](NOTICE)).
