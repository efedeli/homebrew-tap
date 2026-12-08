# icy: efedeli's frozen fork of tuna-os/bluefin-cli (v0.15.11), built from source. No prebuilt binaries.
# The fork itself carries the changes (no countme ping, no self-update, no AI bundle); see its NOTICE.
class Icy < Formula
  desc "Shell setup, tool bundles and theming (frozen fork of tuna-os/bluefin-cli)"
  homepage "https://github.com/efedeli/icy"
  url "https://github.com/efedeli/icy.git",
      tag:      "v0.16.2",
      revision: "c6b13dc3185fe78b3d3b76c9349704fa9718d6fa"
  license "Apache-2.0"

  depends_on "go" => :build

  def install
    ENV["CGO_ENABLED"] = "0"
    ldflags = "-X github.com/efedeli/icy/cmd.version=#{version}"
    system "go", "build", *std_go_args(ldflags:)
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/icy --version")
  end
end
