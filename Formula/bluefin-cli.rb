# bluefin-cli built from source, from efedeli's fork of tuna-os/bluefin-cli at a tag that was read
# before it was pinned here. No tuna-os binaries. To move to a newer tag, see README.md.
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
    # Build without it. inreplace fails the build if upstream changes this line, so a new tag
    # gets a fresh look.
    inreplace "cmd/root.go", "go countme.Count(reportedVersion())",
                             "_ = countme.Count // countme ping removed by efedeli/tap"

    ENV["CGO_ENABLED"] = "0"
    ldflags = "-s -w -X github.com/tuna-os/bluefin-cli/cmd.version=#{version}"
    system "go", "build", *std_go_args(ldflags:)
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/bluefin-cli --version")
  end
end
