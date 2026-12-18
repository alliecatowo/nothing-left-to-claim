# Contributing

Thanks for wanting to help. Here is the short version.

1. **Open an issue first.** Describe the bug or idea so we can agree on the approach before you spend time on code.
2. **Keep pull requests small.** One change per PR is easier to review and faster to merge.
3. **Use conventional commits.** For example `fix: handle empty input` or `feat: add dark mode`. PR titles should follow the same style.
4. **Run the project's checks** (see below) before you push.
5. **Be kind.** Everyone here follows the [Code of Conduct](CODE_OF_CONDUCT.md).

Found a security problem? Please do not open a public issue. See [SECURITY.md](SECURITY.md).

## Development

The cartridge is standalone C built with GBDK-2020 (tested with 4.5.0); the art exporter and host tests use Python 3's standard library, and the emulator tests use PyBoy (tested with 2.7.0). The Makefile defaults to the macOS ModRetro toolchain directory; for another install, pass `GBDK=/path/to/gbdk` and `PYBOY_PY=/path/to/pyboy/python` to `make`.

```sh
make                  # build build/nothing-left-to-claim.gbc
make test             # host checks: C world test plus Python content/art tests (no PyBoy needed)
make verify           # build, run make test, then the full PyBoy playthroughs
make verify-preview   # round-trip a checkpoint through the browser preview (needs Node.js)
make clean
python3 -B tools/preview.py   # local browser preview
```

There is no CI, so please run at least `make test` (and `make verify` if you touched game logic) before opening a PR.

## License

By contributing, you agree that your contribution is dual licensed as MIT OR Apache-2.0 (see [LICENSE-MIT](LICENSE-MIT) and [LICENSE-APACHE](LICENSE-APACHE)), without any additional terms or conditions.
