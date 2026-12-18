#!/usr/bin/env python3
"""Check the twg formula's Mac binaries from Linux, without a Mac (PLT-1090).

For each current Mac below, asks brew which url and sha256 the formula gives on that Mac, downloads the
file once, and checks that:
- its sha256 matches the formula;
- it is a Mach-O executable for that CPU;
- its minimum macOS version is at or below that Mac's macOS;
- it links only to libraries that ship with macOS (ALLOWED_LIBS); a new one fails until it is added;
- it is signed by Atlassian (team ID, not ad hoc). The signature itself is not verified, but the sha256
  pin already ties the file to the one Atlassian published.

Usage: python3 -I twg_mac_sim.py   (needs brew with efedeli/tap tapped, and network access)
"""

import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
import urllib.request

FORMULA = "efedeli/tap/twg"
TEAM_ID = "UPXU4CQZ5P"  # Atlassian's Apple team ID, seen on an Intel Mac CI run on 2026-12-18

# Macs Apple still supports (update each autumn): macOS 27 dropped Intel, so Intel Macs stop at 26.
TARGETS = [
    ("arm64_golden_gate", "arm64", (27, 0)),
    ("arm64_tahoe", "arm64", (26, 0)),
    ("arm64_sequoia", "arm64", (15, 0)),
    ("tahoe", "x86_64", (26, 0)),
    ("sequoia", "x86_64", (15, 0)),
]

# What twg 1.6.1 links, all of it part of macOS itself (/usr/lib), so every Mac has it. Anything new,
# such as a Homebrew or @rpath library, fails: check that every current Mac has it, then add it here.
ALLOWED_LIBS = {
    "/usr/lib/libSystem.B.dylib",
    "/usr/lib/libc++.1.dylib",
    "/usr/lib/libicucore.A.dylib",
    "/usr/lib/libresolv.9.dylib",
}

CPU = {0x0100000C: "arm64", 0x01000007: "x86_64"}
LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_REEXPORT_DYLIB = 0xC, 0x80000018, 0x8000001F
LC_LAZY_LOAD_DYLIB, LC_LOAD_UPWARD_DYLIB = 0x20, 0x80000023
DYLIB_CMDS = {LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_REEXPORT_DYLIB, LC_LAZY_LOAD_DYLIB, LC_LOAD_UPWARD_DYLIB}
LC_BUILD_VERSION, LC_VERSION_MIN_MACOSX, LC_CODE_SIGNATURE = 0x32, 0x24, 0x1D
CS_ADHOC = 0x2


def variations():
    out = subprocess.run(["brew", "info", "--json=v2", "--variations", FORMULA],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)["formulae"][0]["variations"]


def download(url, folder):
    path = os.path.join(folder, url.rsplit("/", 1)[1])
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "twg-mac-sim"})
        with urllib.request.urlopen(req) as resp, open(path, "wb") as f:
            while chunk := resp.read(1 << 20):
                f.write(chunk)
    return path


def version(packed):
    return (packed >> 16, (packed >> 8) & 0xFF)


def macho(path):
    """Return arch, filetype, minos, dylibs, team ID and code-signing flags of a thin 64-bit Mach-O."""
    with open(path, "rb") as f:
        data = f.read()
    magic, cputype, _, filetype, ncmds, _, _, _ = struct.unpack_from("<IiiIIIII", data, 0)
    if magic != 0xFEEDFACF:
        raise ValueError(f"not a thin 64-bit Mach-O (magic {magic:#x})")
    info = {"arch": CPU.get(cputype & 0xFFFFFFFF, hex(cputype)), "filetype": filetype,
            "minos": None, "libs": [], "team": None, "cs_flags": None}
    off = 32
    for _ in range(ncmds):
        cmd, size = struct.unpack_from("<II", data, off)
        if cmd in DYLIB_CMDS:
            name_off = struct.unpack_from("<I", data, off + 8)[0]
            info["libs"].append(data[off + name_off:off + size].split(b"\0", 1)[0].decode())
        elif cmd == LC_BUILD_VERSION:
            platform, minos = struct.unpack_from("<II", data, off + 8)
            if platform == 1:  # macOS
                info["minos"] = version(minos)
        elif cmd == LC_VERSION_MIN_MACOSX:
            info["minos"] = version(struct.unpack_from("<I", data, off + 8)[0])
        elif cmd == LC_CODE_SIGNATURE:
            info["team"], info["cs_flags"] = signer(data, *struct.unpack_from("<II", data, off + 8))
        off += size
    return info


def signer(data, dataoff, _size):
    """Team ID and flags from the signature's CodeDirectory (big-endian blobs)."""
    magic, _, count = struct.unpack_from(">III", data, dataoff)
    if magic != 0xFADE0CC0:
        return None, None
    for i in range(count):
        slot, blob = struct.unpack_from(">II", data, dataoff + 12 + 8 * i)
        if slot != 0:  # CSSLOT_CODEDIRECTORY
            continue
        cd = dataoff + blob
        if struct.unpack_from(">I", data, cd)[0] != 0xFADE0C02:
            return None, None
        cd_version, flags = struct.unpack_from(">II", data, cd + 8)
        team_off = struct.unpack_from(">I", data, cd + 48)[0] if cd_version >= 0x20200 else 0
        team = data[cd + team_off:cd + team_off + 32].split(b"\0", 1)[0].decode() if team_off else None
        return team, flags
    return None, None


def main():
    folder = tempfile.mkdtemp(prefix="twg-mac-sim-")
    found = variations()
    failures = []
    for tag, arch, mac in TARGETS:
        stable = (found.get(tag) or {}).get("urls", {}).get("stable")
        if not stable:
            failures.append(f"{tag}: brew gives no url for this Mac")
            continue
        path = download(stable["url"], folder)
        with open(path, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        info = macho(path)
        problems = []
        if digest != stable["checksum"]:
            problems.append(f"sha256 {digest} is not the formula's {stable['checksum']}")
        if info["arch"] != arch or info["filetype"] != 2:  # MH_EXECUTE
            problems.append(f"{info['arch']} file type {info['filetype']}, expected an {arch} executable")
        if info["minos"] is None or info["minos"] > mac:
            problems.append(f"needs macOS {info['minos']}, this Mac has {mac}")
        extra = sorted(set(info["libs"]) - ALLOWED_LIBS)
        if extra:
            problems.append(f"links libraries not on the macOS list: {', '.join(extra)}")
        if info["team"] != TEAM_ID or info["cs_flags"] is None or info["cs_flags"] & CS_ADHOC:
            problems.append(f"signed by team {info['team']} (flags {info['cs_flags']}), expected {TEAM_ID}")
        minos = ".".join(map(str, info["minos"] or ()))
        print(f"{'FAIL' if problems else 'ok  '} {tag:<18} {os.path.basename(path)}  needs macOS {minos}, "
              f"{len(info['libs'])} system libraries, team {info['team']}")
        failures += [f"{tag}: {p}" for p in problems]
    for line in failures:
        print("  " + line)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
