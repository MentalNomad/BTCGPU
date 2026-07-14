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
  `1cd044f876c7e3cd260b243a350b30f55afdabac`.
* Artifact: `2026/1776960000_asmap.dat` (filled encoding).
* SHA-256: `0538a45602c588009e1b418f5297bfedb532888e0e3c36d075e5e0d13e92a237`.
* Verification: the `fjahr` detached signature over the epoch's `SHA256SUMS`
  verified with the repository-provided builder key
  `B45AB6D20861AC21D276B826F13D1E9D890798CD`.

Map data is release-pinned and is never downloaded by a running node. A future
map update must repeat this provenance and attestation verification.
