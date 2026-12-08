# bluefin-cli built from source from efedeli's fork of tuna-os/bluefin-cli. No tuna-os binaries.
# The fork is frozen at v0.15.11 and does not follow upstream; see README.md.
class BluefinCli < Formula
  desc "Shell config, tool bundles and theming (efedeli fork of tuna-os/bluefin-cli)"
  homepage "https://github.com/efedeli/bluefin-cli"
  url "https://github.com/efedeli/bluefin-cli.git",
      tag:      "v0.15.11",
      revision: "dade6aa500d1071f9db62c45e2050416eed970e6"
  license "Apache-2.0"

  depends_on "go" => :build

  def install
    # Upstream sends a weekly "countme" ping to Fedora from every command, shell start included.
    # Build without it.
    inreplace "cmd/root.go", "go countme.Count(reportedVersion())",
                             "_ = countme.Count // countme ping removed by efedeli/tap"
    # Update checks (menu, doctor, `bluefin-cli update`) ask GitHub for tuna-os's latest release.
    # Ask the frozen fork instead: it has no releases, so they report nothing to upgrade to.
    inreplace "internal/update/update.go", 'const repo = "tuna-os/bluefin-cli"',
                                           'const repo = "efedeli/bluefin-cli"'

    ENV["CGO_ENABLED"] = "0"
    ldflags = "-X github.com/tuna-os/bluefin-cli/cmd.version=#{version}"
    system "go", "build", *std_go_args(ldflags:)
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/bluefin-cli --version")
  end
end
