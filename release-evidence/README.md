# BTG 21.3 embedded ASmap evidence

## Pinned input

* Upstream repository: `https://github.com/bitcoin-core/asmap-data`
* Upstream snapshot commit: `aaa9438a049cb9eb8dbb15d2cabfb7abba8862da`
* Filled map introduction: `45d2c3c03e37f66f1c4fc7324e0a538b379739d1`
* Fabian Jahr attestation introduction: `157423ac2cb5ee7985fe5f0ec15861bed204b1c6`
* Vendored artifact: `2026/1788801420_asmap.dat` (filled encoding)
* Vendored path: `src/node/data/ip_asn.dat`
* Size: 1,582,208 bytes
* SHA-256: `03580ade8ec0036ad3d6a5a91602b995c89387f722d3fee58127219de6aafc12`

At verification on 2026-10-03, the upstream `latest_asmap.dat` has the same
SHA-256. The `1788801420` GitHub release tag contains the raw inputs; the
encoded map and its attestations were committed to the data repository after
that tag. The vendored binary is the encoded filled artifact above.

## Attestation verification

The repository-provided `builder-keys/fjahr.gpg` key was imported into a
temporary GPG home. GPG verified the detached signature over the pristine
`attestations/2026/1788801420/fjahr/SHA256SUMS` manifest:

```
gpg: Good signature from "Fabian Jahr <fjahr@protonmail.com>" [unknown]
Primary key fingerprint: B45A B6D2 0861 AC21 D276 B826 F13D 1E9D 8907 98CD
```

The SHA-256 of both the upstream filled map and the vendored file matches the
manifest entry. The `[unknown]` label is the local trust database status, not
a signature failure. Signature verification requires the manifest's original
LF bytes; Windows checkout newline conversion changes the signed data.
See `asmap-verification-20261003.md` for the complete pinned revision, command,
fingerprint, and output record.

## Reproducible header check

```
python3 contrib/asmap/embed.py src/node/data/ip_asn.dat src/embedded_asmap.h
sha256sum src/node/data/ip_asn.dat src/embedded_asmap.h
```

The generated header SHA-256 is
`7c42355684ed9caff303e96ae3eeea4ba206be946d7edbba46c3901dc8165562`.
The header is intentionally not versioned; a clean build regenerates it from
the vendored binary.

## Build and test evidence

The October validation checkout is `/root/BTCGPU-21.3-asmap-refresh` on
`build.e`. The prior `/root/BTCGPU-21.3-asmap` checkout was not changed. The
tested source tree is `7c0a0164f74e09ba681eab9f43bf529e3bd01ef5` (the
same tree as local commit `e842ce86c7ee9d0b4f8bd65b16729455f35fcf87`).
The remote commit ID differs because patches were applied onto an independent
checkout; tree identity was verified before testing.

Reproduce the wallet-enabled build using the established Berkeley DB 4.8
prefix from the 21.3 review build:

```sh
cd /root/BTCGPU-21.3-asmap-refresh
./autogen.sh
./configure --without-gui --without-zmq --without-miniupnpc --disable-bench \
  BDB_CFLAGS=-I/root/BTCGPU-review-build/bdb48-prefix/include \
  'BDB_LIBS=-L/root/BTCGPU-review-build/bdb48-prefix/lib -ldb_cxx-4.8 -ldb-4.8'
make -j8
make -C src test/test_bitcoin -j8
```

The configure invocation is also recorded by `./config.status --config`.
`autogen-20261003.log`, `configure-20261003.log`, `build-all-20261003.log`,
and `build-unit-20261003.log` are preserved in this checkout's remote
`release-evidence/` directory. The build.e host uses OpenSSL 3; the test
runner was given the test-only `release-evidence/openssl-legacy.cnf` provider
configuration for RIPEMD-160. This does not change the daemon or release
configuration.

```sh
export OPENSSL_CONF="$PWD/release-evidence/openssl-legacy.cnf"
src/test/test_bitcoin
src/test/test_bitcoin --run_test=addrman_tests/embedded_asmap_decode
python3 test/functional/test_runner.py --configfile=test/config.ini \
  --jobs=4 --timeout-factor=2
```

The focused `addrman_tests/embedded_asmap_decode` unit case and
`feature_asmap.py` passed, including default embedded loading, explicit
disable, external override and failure, and populated `peers.dat` re-bucketing.
The daemon logs the active embedded ASmap version as
`16f6d40a9d9ef2c53277271856fa0a66d25d7d2fe22c017e74730ff18ab89351`;
this is the decoded map's serialized version hash, not the binary file SHA-256.
After two test-only fixes, `feature_asmap.py`, `p2p_compactblocks.py`, and
`feature_btg_finalize_block.py` passed together (3/3) in
`functional-focused-final-20261003.log`. The full unit binary passed 459/459
cases in `unit-full-finalfix-20261003.log`.

The first four-job full functional run had one finalization synchronization
timeout; that case passed in isolation. The next two-job run had five failures:
three RPC startup failures coincided with a `build.e` DHCP lease loss
(2026-10-03 22:32:11–22:34:22 UTC, confirmed in `systemd-networkd`), and
two test failures exposed an unpadded block-hash string and mocktime advancing
before peer block synchronization. The latter two were corrected in a separate
test-only commit. These runs remain failed evidence; their logs are
`functional-full-20261003.log` and `functional-full-jobs2-20261003.log`.

The next four-job aggregate attempt was interrupted at 61/199 by a `build.e`
reboot (new boot at 2026-10-03 23:06 UTC). Its partial log is
`functional-full-finalfix-20261003.log`; it is not a passing result. After the
reboot, a fresh four-job aggregate run passed: 194 passed, five expected skips,
zero failures, 761 seconds elapsed. The complete result is in
`functional-full-postreboot-20261003.log`.

`make -C src -n clean` lists the generated header. `make dist` included
`src/node/data/ip_asn.dat`, `contrib/asmap/embed.py`, and `doc/asmap.md` in
`bitcoin-gold-0.21.3.tar.gz` (SHA-256
`65f824b565223a1f7fbfdb30d6508e1ce678cbfde136d16d2908bf3d85f9c6ff`).
This final archive includes both corrected functional tests. It was extracted
into `/root/BTCGPU-21.3-asmap-distbuild-final` without a generated header;
its embedded map member hashes to the signed SHA-256 above. A wallet-enabled
daemon build from this exact archive succeeded, regenerating the same header
SHA-256. Its `bgoldd` SHA-256 is
`0e28f1712474d818099b29445dc1720dc02741a848436b6ccdba2201154c732c`;
`bgoldd -version` reports
`v0.21.3.0-g7aafdefd25acc9adaf6954a7e36e71db2e4c1361` because the
distribution hook copied the remote checkout's Git version metadata. The
archive build used the same `./configure` flags above followed by
`make -j8 src/bgoldd`. Logs and
manifests are `dist-final-20261003.log`,
`dist-asmap-files.txt`, `source-archive-sha256.txt`,
`dist-final-configure-20261003.log`, `dist-final-build-daemon-20261003.log`,
`dist-final-hashes-20261003.txt`, and `dist-final-version-20261003.txt`.
The Autotools tarball does not include `build_msvc` (a pre-existing packaging
scope); validate the Windows project from a Git/source checkout, not that
tarball.

The in-checkout `bgoldd -version` is `v0.21.3.0-unk`; its SHA-256 is
`2abf35c38b0875cca884a69f93bf8d847f255e96a01945f7c82eaa26be1080a0`.
It is a validation binary, not a tagged release binary. Regenerate manpages
and rebuild after the RC tag/version is fixed. MSVC project generation and the
Windows Python header command were checked locally; an MSBuild compile is
still pending on a configured Windows builder.
