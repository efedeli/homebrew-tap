# efedeli/homebrew-tap

Homebrew formulae I control. icy is built from source from my own fork, so nothing installs a
third party's prebuilt binaries. twg is the one exception: it is closed source, so its formula
installs the maker's (Atlassian's) own binaries, pinned by version and SHA-256.

```sh
brew tap efedeli/tap
brew install efedeli/tap/icy
brew install efedeli/tap/twg
```

In a Brewfile (Homebrew 7 needs the tap marked trusted):

```ruby
tap "efedeli/tap", trusted: true
brew "efedeli/tap/icy"
brew "efedeli/tap/twg"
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

## twg

[Teamwork Graph CLI](https://github.com/atlassian/twg-cli), Atlassian's planned successor of `acli`.
Atlassian ships it only through a `curl | bash` installer, macOS and Windows packages, and bare
binaries on its CDN, with no Homebrew formula. `Formula/twg.rb` installs those bare binaries for
macOS and Linux (arm64 and x64). The sums come from Atlassian's `SHA256SUMS-v<version>` file.

- `bin/twg` is a wrapper that sets `DO_NOT_TRACK=1` and `TWG_DISABLE_3P_DATA_TELEMETRY=1`, which
  turn off the CLI's own analytics. Atlassian's audit log still records each command on the
  server side; that is an org setting.
- twg cannot tell how a Cellar binary was installed (`installMethod: unknown` in
  `~/.config/twg/install.json`), so `twg upgrade` refuses to replace it. Upgrade with
  `brew upgrade twg`. Ignore its advice to reinstall from the installation page.
- Sign in with `twg login`. `twg setup` and `twg skills install` link skills into
  `~/.claude/skills`, and `twg setup` also starts a background upkeep job. In 1.6.1 neither adds
  Claude Code hooks. The binary has code for hooks that upload session transcripts to Atlassian, but
  the commands that install them (`twg memory auto enable`, `twg agent-session setup`) are not in
  this build. Checked in a throwaway home without signing in, including the setup step Atlassian's
  installer runs; not checked while signed in.

**Bump:** read `version` from <https://teamwork-graph.atlassian.com/cli/manifest.json> (or run
`brew livecheck efedeli/tap/twg`), take the four sums from
`https://teamwork-graph.atlassian.com/cli/SHA256SUMS-v<version>`, and update the urls and sums.
Run `brew audit --strict efedeli/tap/twg` on its own: it fails with one known false positive,
`Use url :stable` on the livecheck url, and should report nothing else. The cop takes the first
`url` in the formula for the stable one, and that is the livecheck url, because livecheck has to
come before the `on_*` blocks. Keep that url as it is. Then
`brew reinstall efedeli/tap/twg && brew test efedeli/tap/twg`. Then check that
`twg memory auto enable --help` and `twg agent-session --help` still fail with "unknown command".
If either works, find out what it writes into `~/.claude/settings.json` before machines upgrade. Watch the manifest's `updatePolicy.minimumVersion`: with `mode: block`, twg refuses to run
below that version (`warn` only prints a notice).

No Mac runs these checks, because Mac runners cost too much. Instead, run
`python3 -I .github/scripts/twg_mac_sim.py` from the tap. It asks brew which file and sha256 each
current Mac would get (Apple silicon on macOS 15, 26 and 27; Intel on 15 and 26) and downloads both
Mac binaries. It then checks that each one:
- matches the sum;
- is built for the right CPU;
- runs on that macOS;
- links only libraries that are part of macOS;
- is signed by Atlassian.

A new library or a new minimum macOS makes it fail. Update its list of Macs each autumn. Pushing the
bump to `main` runs `.github/workflows/twg.yml` on Linux, which repeats the install, the checks above
and the Mac simulation. It does not sign in.
