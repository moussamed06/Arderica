<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/logo-white.svg"><img src="brand/logo.svg" alt="Arderica" height="44"></picture></h1>

Opens reservoir models in 3D, with engineering tools and a Python editor beside them. Reads Eclipse, Intersect and OPM Flow files. Your files stay on your computer.

**[Website and live demo](https://arderica.site/)**: try it in the browser, with a real field.

Named after the place near Susa, Ardericca, where Herodotus described a well that gave asphalt, salt and oil.

**Early version.** The tools match independent calculations, but no petroleum engineer has reviewed them yet. Do not base decisions on them alone.

<picture><source media="(prefers-color-scheme: dark)" srcset="brand/screenshot-dark.webp"><img src="brand/screenshot-light.webp" alt="The Norne field in 3D, coloured by oil saturation, with well names, the date slider and the oil rate of well B-1H"></picture>

*Norne field model from [opm-data](https://github.com/OPM/opm-data), under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).*

## Start

One line installs it, or updates it. You do not need Python or Git.

Windows, in PowerShell:

```
irm https://arderica.site/install.ps1 | iex
```

Mac and Linux, in Terminal:

```
curl -LsSf https://arderica.site/install.sh | sh
```

Arderica opens in a window of its own on Windows and Linux, and in a browser tab on a Mac, where nobody has checked yet that the window shows the 3D model. An icon starts it next time. The scripts are [install.ps1](site/install.ps1) and [install.sh](site/install.sh). If you already use Python 3.10 or newer:

```
pip install https://github.com/moussamed06/Arderica/archive/refs/heads/main.zip
arderica                      # opens in your browser; choose your files there
arderica path/to/MODEL        # opens a model: MODEL.EGRID, .INIT, .UNRST, .SMSPEC, .UNSMRY
arderica-window               # its own window instead of a browser tab. Windows and Mac: pip install "pywebview>=6.2" first
```

To run simulations you need OPM Flow. The one-line install adds it on Linux with an Intel or AMD processor; with pip, run `pip install opm opm-simulators` there. For Mac and Windows there is no ready-made version, so you need the OPM Flow program itself. No model at hand? The first screen opens Norne or SPE1 for you.

## What it does

| Part | What you can do |
|---|---|
| **3D** | Colour by any property, slice, filter, play through time, see wells and faults, compare many runs |
| **Tools** | Net pay from logs, fluid properties, well rate, oil and gas in place, match with history, decline and forecast, water flood, value of the plan |
| **Python** | Use the open model in code, draw charts, and colour the 3D model by your own numbers with `show(values, "Name")`. "Show as Python" turns any form into code |
| **OPM Flow** | Run a simulation deck and open the result. Results go to a new folder, never over your files |

## Share a model as one file

```
arderica-page viewer.html                                     # an empty viewer: open your own files in it
arderica-page norne.html NORNE_ATW2013 --name "Norne field"   # a page with the model inside
```

The page needs no installation. The 3D view works offline; Python in the page is loaded from cdn.jsdelivr.net on the first run. OPM Flow and other compiled packages do not run in the page. Values are rounded to about 4 digits, and only some dates and properties are kept (`--steps`, `--props`).

## Safety

Arderica answers only your own computer, and only with the secret token in the address it prints. Code typed in the editor can do anything you can do on that computer, so run only code you trust.

## Not there yet

Sections along a line, local grid refinements, dual porosity, well paths from surveys, flow diagnostics and seismic. The 3D view was tested in Chromium on Linux only. Full comparison with ResInsight and all test results: [docs/design.md](docs/design.md).

## For developers

| File | Job |
|---|---|
| `arderica/workbench.py` | Model reader, tools, running code. The same file runs in the browser and on the computer |
| `arderica/app.py` | The program on your computer |
| `arderica/window.py` | The same program in a window of its own |
| `arderica/page.py` | Builds the page |
| `arderica/web/` | 3D interface, tools panel, file reader |
| `examples/` | Small copies of two open models, for the example buttons and the demo |
| `site/` | The website. `python site/build.py _site` builds it; Vercel builds and publishes it after every push to `main` (`vercel.json`) |
| `tests/` | `python -m unittest discover tests`; `check_reader` compares the reader with XTGeo and resfo; `check_window.py` opens a real window on Windows or Mac |

Test models: [opm-data](https://github.com/OPM/opm-data) (ODbL) and [xtgeo-testdata](https://github.com/equinor/xtgeo-testdata). Only the small copies in [examples](examples/README.md) are kept here.

## Support

Arderica is free. If it helps you, you can [support it on Ko-fi](https://ko-fi.com/moussamed).

## Licence

[Apache-2.0](LICENSE): free to use, change and share, also in companies. The model data in `examples/` is under the [Open Database License](examples/README.md) instead. The photo of Moussa Mohamed Sid'Ahmed (`site/img/moussa.webp`) is not under these licences: all rights reserved. OPM Flow has its own licence (GPL); Arderica starts it as a separate program and does not contain it.
