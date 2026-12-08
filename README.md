# efedeli/homebrew-tap

Homebrew formulae built from source from forks I control, so that nothing installs a third
party's prebuilt binaries.

```sh
brew tap efedeli/tap
brew install efedeli/tap/bluefin-cli
```

In a Brewfile (Homebrew 7 needs the tap marked trusted):

```ruby
tap "efedeli/tap", trusted: true
brew "efedeli/tap/bluefin-cli"
```

## bluefin-cli

Built from [efedeli/bluefin-cli](https://github.com/efedeli/bluefin-cli), a fork of
[tuna-os/bluefin-cli](https://github.com/tuna-os/bluefin-cli) (Apache-2.0) taken at v0.15.11. The
company has no contract with tuna-os, and bluefin-cli's output runs in every new shell
(`eval "$(bluefin-cli init bash)"`), so the formula builds that pinned tag and commit with Go instead
of downloading tuna-os's release binaries.

**The fork is frozen.** It does not follow upstream. A change we want goes in as a commit on the
fork, then a new tag, then a new `tag:` and `revision:` in `Formula/bluefin-cli.rb`
(`git rev-parse <tag>^{commit}`). Test with
`brew install --build-from-source efedeli/tap/bluefin-cli && brew test efedeli/tap/bluefin-cli`;
machines move with `brew update && brew upgrade bluefin-cli`.

Changes from upstream, made in the formula (the fork is an unmodified copy of v0.15.11):

- The weekly countme ping to Fedora is removed.
- Update checks (`bluefin-cli update`, the menu, `doctor`) ask the fork, which has no releases,
  instead of tuna-os, so nothing tells you to upgrade.
- Only the standard binary is built, not `bluefin-cli-plus`.

The Fedora URL still appears in the binary: `bluefin-cli countme --status` prints it. Nothing calls
the code that sends the ping.

Network use that remains, only when you run it: `install` bundles, fonts and wallpapers download
what they install, and sunset themes look up a place name at open-meteo.com. Don't run
`bluefin-cli install ai`: it installs AI tools nobody has approved.

GitHub Actions are turned off on the fork, so its upstream release workflows never run.
