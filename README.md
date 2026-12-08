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
[tuna-os/bluefin-cli](https://github.com/tuna-os/bluefin-cli) (Apache-2.0). The company has no
contract with tuna-os, and their output runs in every new shell (`eval "$(bluefin-cli init bash)"`),
so the formula pins a tag and commit that were read first, and builds with Go instead of
downloading tuna-os's release binaries.

Changes from upstream, all made in the formula (the fork itself is an unmodified copy):

- The weekly countme ping to Fedora is removed at build time.
- Only the standard binary is built, not `bluefin-cli-plus`.

Things it still does on the network, only when you run them: `bluefin-cli update` and the menu ask
the GitHub API for tuna-os's latest release (installs from Homebrew are never replaced, it prints
`brew upgrade bluefin-cli`); `install` bundles, fonts and wallpapers download what they install;
sunset themes look up a place name at open-meteo.com. Don't run `bluefin-cli install ai`: it
installs AI tools nobody has approved.

GitHub Actions are turned off on the fork, so its upstream release workflows never run.

### Move to a newer upstream tag

```sh
gh repo clone efedeli/bluefin-cli && cd bluefin-cli
git remote add upstream https://github.com/tuna-os/bluefin-cli
git fetch upstream --tags
git log --stat v0.15.11..v0.15.12        # read it: cmd/, internal/shell/resources/, internal/countme/
git diff v0.15.11..v0.15.12 -- internal/shell/resources/shell.sh   # this is what runs in every shell
git push origin v0.15.12
```

Then in `Formula/bluefin-cli.rb` set `tag:` and `revision:` (`git rev-parse v0.15.12^{commit}`),
and check that the `inreplace` line still matches. Test with
`brew install --build-from-source efedeli/tap/bluefin-cli && brew test efedeli/tap/bluefin-cli`.
Installed machines move with `brew update && brew upgrade bluefin-cli`.
