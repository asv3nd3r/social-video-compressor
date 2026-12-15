# Changelog

## 0.1.1 · 2026-12-15

- Include the MIT notice at the repository root and in the install folder. Declare the license in the skill header.
- Document installation for Antigravity, upgrades, CLI requirements and reproducible ZIP packaging.
- Test the standalone installation outside the checkout, including failure when the bundled recipes are missing.
- Add a two-profile benchmark using generated footage. Configure checks for Linux, macOS and Windows.
- Keep the presets, encoding behavior, command line and public skill name unchanged.

## 0.1.0 · 2026-12-14

- Ship local inspection and compression with FFmpeg, direct recipes and a Python helper.
- Offer voice, stereo, action and Full HD quality profiles. Copy compatible mono or stereo AAC-LC audio in quality mode.
- Check output streams, preserve the input and refuse to overwrite existing output files.
