# Embedded ASN map

Bitcoin Gold 21.3 embeds an IP-to-ASN map used only for peer-address bucketing.
It improves peer-set diversity by treating IPv4 and IPv6 addresses controlled by
the same ASN as one network group. It does not affect consensus, block
validation, peer admission, or wallet behavior.

The embedded map is enabled by default. Use `-asmap=0` to retain legacy `/16`
IP-prefix bucketing for troubleshooting. `-asmap` and `-asmap=1` explicitly
select the embedded map. `-asmap=<path>` selects an operator-supplied binary
map instead; an explicitly supplied missing or invalid map remains a startup
error.

## Bundled map provenance

* Source: `bitcoin-core/asmap-data`, commit
  `aaa9438a049cb9eb8dbb15d2cabfb7abba8862da`.
* Artifact: `2026/1788801420_asmap.dat` (filled encoding, 1,582,208 bytes),
  introduced by upstream commit `45d2c3c03e37f66f1c4fc7324e0a538b379739d1`.
* SHA-256: `03580ade8ec0036ad3d6a5a91602b995c89387f722d3fee58127219de6aafc12`.
* Verification: the `fjahr` detached signature over the epoch's `SHA256SUMS`
  verified with the repository-provided builder key
  `B45AB6D20861AC21D276B826F13D1E9D890798CD`.

Map data is release-pinned and is never downloaded by a running node. A future
map update must repeat this provenance and attestation verification.
