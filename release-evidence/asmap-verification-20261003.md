# September 2026 ASmap verification

Official source: `https://github.com/bitcoin-core/asmap-data`, snapshot commit
`aaa9438a049cb9eb8dbb15d2cabfb7abba8862da`. The filled binary first
appeared in `45d2c3c03e37f66f1c4fc7324e0a538b379739d1`; Fabian Jahr's
attestation appeared in `157423ac2cb5ee7985fe5f0ec15861bed204b1c6`.
The GitHub release tag `1788801420` contains the raw inputs and predates the
encoded binary.

Verify from a checkout with Git newline conversion disabled:

```sh
gpg --homedir "$verification_gpg_home" --import builder-keys/fjahr.gpg
gpg --homedir "$verification_gpg_home" --verify \
  attestations/2026/1788801420/fjahr/SHA256SUMS.asc \
  attestations/2026/1788801420/fjahr/SHA256SUMS
sha256sum 2026/1788801420_asmap.dat latest_asmap.dat
cd 2026
sha256sum -c ../attestations/2026/1788801420/fjahr/SHA256SUMS --ignore-missing
```

Result on 2026-10-03:

```
gpg: Good signature from "Fabian Jahr <fjahr@protonmail.com>" [unknown]
Primary key fingerprint: B45A B6D2 0861 AC21 D276 B826 F13D 1E9D 8907 98CD
03580ade8ec0036ad3d6a5a91602b995c89387f722d3fee58127219de6aafc12  2026/1788801420_asmap.dat
03580ade8ec0036ad3d6a5a91602b995c89387f722d3fee58127219de6aafc12  latest_asmap.dat
1788801420_asmap.dat: OK
1788801420_asmap_unfilled.dat: OK
```

The signed `SHA256SUMS` manifest contains the same SHA-256 for
`1788801420_asmap.dat`. The vendored `src/node/data/ip_asn.dat` has this SHA-256
and is 1,582,208 bytes. The repository's `.gitattributes` marks this path
binary. Before commit, its staged Git blob OID and the raw file OID both were
`e8383dc97d20c5af4ae5deb9ef8c89da56288265`; a clean checkout on build.e
reproduced the SHA-256 above.

The previous April artifact's committed blob had been reduced to 1,532,793
bytes, while the upstream file was 1,556,546 bytes. The old path lacked a
binary Git attribute under a Windows checkout with line-ending conversion.
The explicit binary attribute prevents this mismatch for the September map.

The generated `src/embedded_asmap.h` SHA-256 is
`7c42355684ed9caff303e96ae3eeea4ba206be946d7edbba46c3901dc8165562`.
The clean source-archive build reproduced both the map and header hashes.
