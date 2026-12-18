# twg: Atlassian's Teamwork Graph CLI, the planned successor of acli.
# Closed source, so unlike icy this formula installs Atlassian's prebuilt binaries (Bun single-file
# executables) from their CDN. The sums are copied from their SHA256SUMS-v<version> file; bump by hand
# from https://teamwork-graph.atlassian.com/cli/manifest.json (version) and that file (sums).
#
# Instead of their curl | bash installer:
# - bin/twg is a wrapper that turns off client analytics (DO_NOT_TRACK, TWG_DISABLE_3P_DATA_TELEMETRY).
# - Sign in with `twg login`. `twg setup` and `twg skills install` link skills into ~/.claude/skills,
#   and setup also starts a background upkeep job. In 1.6.1 they add no Claude Code hooks: the binary
#   has code for hooks that upload session transcripts, but the commands that install them are not in
#   this build (checked signed out). Re-check on each bump, see the README.
# - Upgrade with `brew upgrade twg`, never `twg upgrade`.
class Twg < Formula
  desc "Atlassian Teamwork Graph CLI (Jira, Confluence, Bitbucket and more)"
  homepage "https://github.com/atlassian/twg-cli"

  # `brew style` flags this url (LivecheckUrlSymbol) and --fix turns it into `url :stable`. Keep it: the
  # cop takes the first url in the formula for the stable one, and livecheck must precede the on_* blocks.
  livecheck do
    url "https://teamwork-graph.atlassian.com/cli/manifest.json"
    strategy :json do |json|
      json["version"]
    end
  end

  on_macos do
    on_arm do
      url "https://teamwork-graph.atlassian.com/cli/twg-darwin-arm64-v1.6.1"
      sha256 "ef58685c2d560b4694472c4950c7a62cce0b3254bb1d2db8b397cb3404692381"
    end
    on_intel do
      url "https://teamwork-graph.atlassian.com/cli/twg-darwin-x64-v1.6.1"
      sha256 "601134a48bfb0dfb2dce1324773f9ac62ac1f97eb2cb502d2b542b38afceb022"
    end
  end

  on_linux do
    on_arm do
      url "https://teamwork-graph.atlassian.com/cli/twg-linux-arm64-v1.6.1"
      sha256 "085be47389c61293733f80a7dbf75899b81678042a22f2e2665527c817d5a28d"
    end
    on_intel do
      url "https://teamwork-graph.atlassian.com/cli/twg-linux-x64-v1.6.1"
      sha256 "e6c9e6772762a11185ad2b6e02559b6dba703cf3fd6111ff9ec33ef51cd8f5d0"
    end
  end

  def install
    libexec.install File.basename(stable.url) => "twg"
    chmod 0755, libexec/"twg"
    (bin/"twg").write_env_script libexec/"twg", DO_NOT_TRACK: "1", TWG_DISABLE_3P_DATA_TELEMETRY: "1"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/twg --version")
  end
end
