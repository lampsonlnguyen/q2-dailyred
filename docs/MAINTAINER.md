# Patcher maintenance

The static site uses JavaScript, no server or Python runtime. GitHub Pages must be configured in Settings → Pages → Source → GitHub Actions. CI publishes the ROM-free app ZIP with the site.

Generate a patch on a trusted local machine using your own unmodified English FireRed v1.0 dump and the matching Daily Red build:
```sh
python3 scripts/generate-bps.py /path/to/firered.gba /path/to/dailyred docs/dailyred.bps
python3 tests/test_bps.py
```
The supported source SHA-1 is 41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc (pret/pokefirered README). The generator validates the source and target markers. Verify the generated patch with a real ROM and test the resulting game on Q2 before publishing. Review the patch size and content: a modern compiler build may rearrange data and a binary patch can contain copyrighted material. Do not publish without appropriate permissions. Commit only the reviewed BPS, never either full ROM. Until a BPS is published, users can select a local patch manually.

Previous releases and Git history may still contain a full ROM; removing it from main does not erase earlier versions. Review and remove affected release assets separately and consider Git history cleanup if necessary.
