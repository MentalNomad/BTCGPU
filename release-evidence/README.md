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

The July wallet-enabled build at `/root/BTCGPU-21.3-asmap` passed 459 unit
tests and the full functional suite using the previously pinned April map.
Those results are historical and do not validate this replacement artifact.
Record the new build commands, map-focused results, full suite results, source
archive inspection, daemon version, and binary hash here after the current
candidate is built on build.e.
