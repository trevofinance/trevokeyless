# Security model

**The keyless checksum provides classification and accidental-corruption detection, not
authentication.** No key material or secret is involved. Anyone can construct a valid
keyless account embedding any Workspace ID.

## What decoding guarantees

- All conforming implementations read the same identifiers from an account that passes
  the keyless checks.
- The embedded Workspace ID identifies the Workspace associated with the account. The
  Trevo Asset Hub runtime establishes permission to act for the Workspace.

## What decoding does not guarantee

- Workspace existence, issuer identity, signing authority, and access permissions
  require separate evidence.
- The checksum is not a cryptographic proof of authorship. Anyone can calculate a valid
  checksum for chosen identifiers.

A random regular account falsely matching a known keyless layout requires a truncated
Blake2b-256 match. A named subaccount has the shortest checksum at 17 bytes.
Accidental corruption similarly demotes an account to `Regular` with overwhelming
probability.

## Additional properties

- Inputs and outputs are public identifiers; constant-time comparison is not required.
- Rust SCALE decoding re-derives `BlockchainAccountInfo` from `AccountId32`, so a payload
  cannot inject contradictory identifiers. This compact representation changed the 1.x
  wire contract; consumers with persisted 1.x values need the one-time migration described
  in the [Rust changelog](../keyless-rust/CHANGELOG.md).
- Decoders bound address length and reject malformed spellings. The deliberate exception
  is the Substrate-compatible two-byte-prefix representation of formats below 64, which
  is accepted on decode but never emitted by encoders.
- Account names are case-sensitive exact bytes. Never trim, case-fold, or normalize
  them; visually similar names can identify different accounts.
- These libraries do not manage keys, sign transactions, contact a chain, or prove
  authorship.

See [SECURITY.md](SECURITY.md) to report a vulnerability privately.
