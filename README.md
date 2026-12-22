# MSNoise Reproducible Papers

Published studies that used [MSNoise](https://github.com/ROBelgium/MSNoise) (or can be reproduced with it),
each with an importable MSNoise project file and, where available, archived data bundles.

📖 **Documentation, paper pages and examples: <https://robelgium.github.io/MSNoise_Reproducible_Papers/>**

Each paper has `project_paper.yaml` (the paper's processing, 1:1) and, when it exists,
`project_recommended.yaml` (same data with current MSNoise best practice).
`examples/` holds case studies, small tests and tutorial data.

## Quick start

```bash
git clone https://github.com/ROBelgium/MSNoise_Reproducible_Papers
mkdir my_project && cd my_project
msnoise db init --from-yaml ../MSNoise_Reproducible_Papers/papers/2016_Taira_Lassen/project_recommended.yaml
msnoise utils run-workflow
```

Or from Python, with the pre-computed bundles where published:

```python
from msnoise.papers import MRP
paper = MRP().get_paper("2016_DePlaen_PitonDeLaFournaise")
project = paper.get_project("dvv")
```

## Papers

<!-- PAPERS_START -->
| Year | Reference | Network | Approach | Data | MSNoise | E2E ✔ | Runs | Project |
|------|-----------|---------|----------|------|---------|-------|------|---------|
| 2007 | [Stehly et al., *GJI*](https://doi.org/10.1111/j.1365-246X.2007.03492.x) | CI - Southern California | Instrumental time-shifts of a broadband station from noise correlations: a 2 s clock drift episode (1992) and a 1 s step (1994) at GSC | ✅ | ❌ | ✅ | paper | [🔗](papers/2007_Stehly_SouthernCalifornia) |
| 2011 | [Taisne et al., *GRL*](https://doi.org/10.1029/2010GL046068) | YA - Piton de la Fournaise, La Réunion | SARA: seismic amplitude ratios of the 2 January 2010 dike intrusion (amplitude step, 5–15 Hz envelopes) | ✅ | ❌ | ✅ | paper | [🔗](papers/2011_Taisne_PitonDeLaFournaise) |
| 2014 | [Lecocq et al., *SRL*](https://doi.org/10.1785/0220130073) | YA - Piton de la Fournaise, La Réunion | Foundation of MSNoise, CC-ZZ only | ✅ | ✅ | ✅ | paper, recommended | [🔗](papers/2014_Lecocq_MSNoiseUndervolc) |
| 2016 | [De Plaen et al., *GRL*](https://doi.org/10.1002/2016GL070078) | PF - Piton de la Fournaise, La Réunion | Single-station SC + AC, 4 frequency bands | ✅ | ✅ | ❌ | paper, recommended | [🔗](papers/2016_DePlaen_PitonDeLaFournaise) |
| 2016 | [Taira & Brenguier, *EPS*](https://doi.org/10.1186/s40623-016-0538-6) | NC - Lassen Volcanic Center, California | CC-ZZ, 3 bands; dv/v drop after the 2014 South Napa earthquake and slow recovery | ✅ | ✅ | ✅ | paper, recommended | [🔗](papers/2016_Taira_Lassen) |
| 2017 | [James et al., *GRL*](https://doi.org/10.1002/2016GL072468) | 7J - Poker Flat, Alaska (permafrost) | Seasonal dv/v of the active layer from buried posthole sensors: fixed reference vs accumulated adjacent stacks vs MSNoise least-squares reconstruction | ✅ | ❌ | ✅ | paper | [🔗](papers/2017_James_PokerFlat) |
| 2018 | [Hable et al., *GJI*](https://doi.org/10.1093/gji/ggy236) | YV, PF - La Réunion (land stations) | Clock errors of land stations from daily noise correlations: GPS failures, drifts, jumps of seconds to minutes (get_clock, get_clock_jumps) | ✅ | ❌ | ✅ | paper | [🔗](papers/2018_Hable_RHUMRUM) |
| 2018 | [Taira et al., *Sci. Adv.*](https://doi.org/10.1126/sciadv.1701536) | EN - Salton Sea geothermal field, California | CC-ZZ on borehole geophones, 5 bands; El Mayor–Cucapah and Brawley drops, long-term trend from fluid extraction | ✅ | ✅ | ✅ | paper, recommended | [🔗](papers/2018_Taira_SaltonSea) |
| 2019 | [De Plaen et al., *Front. Earth Sci.*](https://doi.org/10.3389/feart.2018.00251) | IV - Mt. Etna, Sicily, Italy | AC with PCC, velocity changes from volcanic activity | ❌ | ✅ | ❌ | paper | [🔗](papers/2019_DePlaen_Etna) |
| 2019 | [Donaldson et al., *Sci. Adv.*](https://doi.org/10.1126/sciadv.aax6642) | Z7 - Northern Volcanic Zone, Iceland (Bárðarbunga-Holuhraun) | SC EN/EZ/NZ on 12 Z7 stations, 2013-2015, 4 bands, stretching and MWCS: 0.4-1 Hz dv/v step across the 2014 dyke reproduced station by station; MSNoise defaults (wavelet per octave) give the same step; the 1-4 Hz long-term rise and part of the seasonal amplitude depend on the rolling reference | ✅ | ✅ | ✅ | paper, recommended | [🔗](papers/2019_Donaldson_Bardarbunga) |
| 2019 | [James et al., *JGR-ES*](https://doi.org/10.1029/2019JF005051) | 7J - Poker Flat, Alaska (permafrost) | Seasonal active-layer dv/v in 18 bands 3-30 Hz from buried posthole sensors: adjacent-stack references reconstructed by MSNoise vs a fixed winter reference | ✅ | ✅ | ❌ | paper | [🔗](papers/2019_James_PokerFlat) |
| 2019 | [Yates et al., *GRL*](https://doi.org/10.1029/2018GL080580) | NZ - White Island (Whakaari), New Zealand | Single-station SC + AC, 2 frequency bands, volcanic/coseismic/seasonal separation | ✅ | ✅ | ❌ | paper | [🔗](papers/2019_Yates_WhiteIsland) |
| 2021 | [Lindner et al., *GRL*](https://doi.org/10.1029/2021GL094659) | BW - Zugspitze, German/Austrian Alps (permafrost) | Seasonal freeze-thaw dv/v of permafrost rock from single-station cross-component correlations (cable-car noise, 2-8 Hz), 2006-2026 | ✅ | ❌ | ✅ | paper | [🔗](papers/2021_Lindner_Zugspitze) |
| 2022 | [Wang et al., *EPSL*](https://doi.org/10.1016/j.epsl.2022.117443) | YH - Northern Hikurangi margin, New Zealand (offshore) | SC on OBS data, dv/v related to slow slip events, MWCS | ✅ | ✅ | ❌ | paper | [🔗](papers/2022_Wang_Hikurangi) |
| 2023 | [Yates et al., *GJI*](https://doi.org/10.1093/gji/ggac469) | YA, NZ - Piton de la Fournaise, La Réunion + Mt. Ruapehu, New Zealand | CC + hierarchical clustering to assess CCF similarity; 2 sites, 2 frequency bands each | ✅ | ✅ | ❌ | paper | [🔗](papers/2023_Yates_ClusteringCCFs) |
| 2024 | [Lee et al., *GRL*](https://doi.org/10.1029/2024GL108883) | OO - Axial Seamount, Juan de Fuca Ridge (offshore, OOI cabled array) | CC-ZZ on 5 cabled OBS, 2015-2023, 3 bands, 14-day stacks, MWCS: dv/v decrease during inflation until a transition in 2018-2019; plus MSNoise defaults with a wavelet read per octave, and a clock check | ✅ | ✅ | ✅ | paper, recommended | [🔗](papers/2024_Lee_AxialSeamount) |
| 2024 | [Yates et al., *JGR Solid Earth*](https://doi.org/10.1029/2024JB029568) | NZ - Mt. Ruapehu, New Zealand | SC + cross-wavelet transform; seasonal snow influence on dv/v and spring eruption timing | ✅ | ✅ | ❌ | paper | [🔗](papers/2024_Yates_RuapehuSnow) |
<!-- PAPERS_END -->

## Examples

<!-- EXAMPLES_START -->
| Example | Kind | Network | Description | Data | Runs |
|---------|------|---------|-------------|------|------|
| [MERAMEX 2004: screening a temporary network around Merapi for timing failures](examples/2004_MERAMEX_Clock) | case study | Z6 - Merapi, central Java, Indonesia | 33 temporary stations, May–Oct 2004; noise correlations flag a timing failure at CHB (30 June – 23 July 2004), supported by earthquake P arrivals | ✅ | recommended |
| [RHUM-RUM 2012–2013: clock errors of ocean-bottom and land stations](examples/2012_RHUMRUM_Clock) | case study | YV - La Réunion, western Indian Ocean (offshore and onshore) | 5 OBS and 4 land stations, Z and horizontals, one year; OBS drift, an OBS clock jump and a land station losing its GPS timing, from get_clock and get_clock_jumps | ✅ | recommended |
| [Vatnajökull 2014–2015: locating noise sources from daily CCFs (Bárðarbunga dyke, Holuhraun eruption)](examples/2014_Vatnajokull_SourceLocation) | case study | Z7 - Vatnajökull, Bárðarbunga and Holuhraun, Iceland | 22 Cambridge stations, May 2014 – Oct 2015, daily ZZ CCFs in 3 bands, 2-D back-projection (MSNoiseResult.locate): the dyke path in Aug 2014 and the eruption site Sep 2014 – Feb 2015, gone after the eruption | ✅ | recommended |
| [Ridgecrest 2019: dv/v across a large earthquake, two references](examples/2019_Ridgecrest) | case study | CI - Ridgecrest, California | 5 stations near the M7.1 rupture; pre-event and late references; MWCS, stretching and WCT | ✅ | recommended |
| [Test: 2 stations, 8 days (Ridgecrest, before the earthquakes)](examples/test_ridgecrest_2sta) | test | CI - Ridgecrest, California | Whole workflow in ~2 min (59 MB); dv/v compared weekly with expected_dvv.csv | ✅ | recommended |
<!-- EXAMPLES_END -->

## Contributing

Add a paper or an example with a pull request: see [CONTRIBUTING.md](CONTRIBUTING.md).
CI checks every file, imports every project with MSNoise master, and runs weekly checks
(links, imports, test examples end to end).
