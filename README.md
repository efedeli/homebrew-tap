# efedeli/homebrew-tap

Homebrew formulae built from source from forks I control, so that nothing installs a third
party's prebuilt binaries.

```sh
brew tap efedeli/tap
brew install efedeli/tap/icy
```

In a Brewfile (Homebrew 7 needs the tap marked trusted):

```ruby
tap "efedeli/tap", trusted: true
brew "efedeli/tap/icy"
```

## icy

Built from [efedeli/icy](https://github.com/efedeli/icy), a fork of
[tuna-os/bluefin-cli](https://github.com/tuna-os/bluefin-cli) (Apache-2.0) taken at v0.15.11 and
renamed. The company has no contract with tuna-os, and the tool's output runs in every new shell
(`eval "$(icy init bash)"`), so the formula builds a pinned tag and commit with Go instead of
downloading anyone's release binaries.

**The fork is frozen.** It does not follow upstream. A change we want goes in as a commit on the
fork, then a new tag, then a new `tag:` and `revision:` in `Formula/icy.rb`
(`git rev-parse <tag>^{commit}`). Test with
`brew install --build-from-source efedeli/tap/icy && brew test efedeli/tap/icy`;
machines move with `brew update && brew upgrade icy`.

The fork itself carries the changes (its `NOTICE` lists them): no countme ping to Fedora, no
self-update, no `ai` bundle and no AI IDEs in the other bundles, bundles only from the binary (no
download fallback), no `curl | sh` installers, and no third-party repackager taps (ublue-os,
colindean): bundles use only homebrew/core, homebrew/cask and taps run by a tool's own maker. Only the standard binary is built, not the
`-tags extra` variant.

icy makes no network calls of its own. Network use happens only when you run a command that
needs it: `install` bundles and fonts download through Homebrew (or winget), and profile
sync uses your own gist through `gh`.

### Renamed from bluefin-cli

`formula_renames.json` maps `bluefin-cli` to `icy`, so `brew update` moves an installed
`efedeli/tap/bluefin-cli` to `icy`. The command name changes too: remove the old
`eval "$(bluefin-cli init bash)" # bluefin-cli shell-config` line from your rc file (or run
`bluefin-cli shell bash off` before upgrading), then `icy shell bash on`. Settings move from
`~/.config/bluefin-cli` to `~/.config/icy`.
