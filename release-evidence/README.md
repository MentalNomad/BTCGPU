# BTG 21.3 embedded ASmap evidence

## Pinned input

* Upstream repository: `https://github.com/bitcoin-core/asmap-data`
* Upstream source commit: `1cd044f876c7e3cd260b243a350b30f55afdabac`
* Vendored artifact: `2026/1776960000_asmap.dat` (filled encoding)
* Vendored path: `src/node/data/ip_asn.dat`
* SHA-256: `0538a45602c588009e1b418f5297bfedb532888e0e3c36d075e5e0d13e92a237`

At implementation time `latest_asmap.dat` named epoch `1783008000`, but the
repository's available attestation directories ended at `1776960000`. This
release therefore pins the newest currently attested artifact rather than an
unattested newer artifact.

## Attestation verification

The repository-provided `builder-keys/fjahr.gpg` key was imported into a
temporary keyring, then the detached signature for the selected epoch's
`SHA256SUMS` was verified:

```
gpg: Good signature from "Fabian Jahr <fjahr@protonmail.com>" [unknown]
Primary key fingerprint: B45A B6D2 0861 AC21 D276 B826 F13D 1E9D 8907 98CD
Subkey: C551 C7A9 5C86 B6D9 42C5 2ECF 145F 599E CE70 D26C
```

The artifact checksum matched the signed checksum above.

## Reproducible header check

```
python3 contrib/asmap/embed.py src/node/data/ip_asn.dat embedded_asmap.h
sha256sum src/node/data/ip_asn.dat embedded_asmap.h
```

On 2026-07-13 the generated header hash was
`fe6ef7c289ab69ca5f8934d56d0938217248b74187665c6f5b962b113c6bba68`; a second
generation produced the identical hash. The generated header is intentionally
not versioned.

## Pending build.e gate

Run these from the clean `/root/BTCGPU-21.3-asmap` worktree using the existing
wallet-enabled dependency environment:

```
./configure --without-gui --without-zmq --without-miniupnpc --disable-bench
make -j8 src/bgoldd
make -C src -j2 test/test_bitcoin
./src/test/test_bitcoin --run_test=addrman_tests/embedded_asmap_decode
python3 test/functional/test_runner.py --configfile=test/config.ini \
  --jobs=4 --timeout-factor=2 feature_asmap.py
python3 test/functional/test_runner.py --configfile=test/config.ini \
  --jobs=4 --timeout-factor=2
```

Record the command output and final `bgoldd --version` / binary SHA-256 here
after the remote build completes. This gate is pending because build.e rejected
the supplied SSH credential during implementation.
