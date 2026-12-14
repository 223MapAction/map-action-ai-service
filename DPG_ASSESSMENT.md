# Digital Public Goods Standard — Self-assessment

This service is one of the four repositories of **Map Action**. The platform is assessed as a whole against the
Digital Public Goods Standard, in a single document:

**https://github.com/223MapAction/map-action-api/blob/main/DPG_ASSESSMENT.md**

What concerns this service in particular:

- **Licence:** AGPL-3.0.
- **Platform independence:** the photo classification engine (`VISION_PROVIDER`), the chat assistant
  (`DEEPSEEK_API_URL`) and the satellite data source (`SATELLITE_PROVIDER`) are settings, each with an open
  alternative. See [docs/vision-engine.md](docs/vision-engine.md) and [docs/satellite-source.md](docs/satellite-source.md).
- **Privacy:** the analysis services receive only the photo, the coordinates or the incident context, never the
  identity of the person who reported. Privacy policy: https://map-action.com/en/privacy/
