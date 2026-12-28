# Example models

Small copies of two open models. The "Open an example" buttons and the website's demo download them.

| Folder | Model | Made from |
|---|---|---|
| `norne` | The Norne field off Norway, 1997 to 2006 | [norne/NORNE_ATW2013.DATA](https://github.com/OPM/opm-data/tree/master/norne) |
| `spe1` | First comparison model of the Society of Petroleum Engineers (Odeh, 1981) | [spe1/SPE1CASE1.DATA](https://github.com/OPM/opm-data/tree/master/spe1), with field and well totals added to its SUMMARY section |

What was changed: the inputs were simulated with OPM Flow 2026.10. Only 24 dates and the most used properties were kept, and values were rounded to about 4 digits. For exact work, simulate the original input.

## Licence

Copyright 2015 Statoil (now Equinor). The inputs, and so these copies, are made available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Rights in the contents are licensed under the [Database Contents License 1.0](https://opendatacommons.org/licenses/dbcl/1-0/). The Apache-2.0 licence of Arderica does not cover the data in this folder.

## Make them again

```
python examples/make.py path/to/NORNE_ATW2013 norne NORNE
python examples/make.py path/to/SPE1CASE1 spe1 SPE1
```
