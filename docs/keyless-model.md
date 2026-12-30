# Keyless account model

A Workspace is a persistent on-chain unit of management. Several people can use one Workspace,
and an organization can use several Workspaces. A Workspace ID identifies that unit.

A keyless account is a 32-byte blockchain account identifier derived from a Workspace
ID, an account type, and any identifier specific to that type.

## Account types

- **Workspace primary account** (`Primary`) — the single keyless account derived from
  the Workspace ID alone.
- **Numbered subaccount** (`NumberedSubaccount`) — an account identified within a
  Workspace by a u32 number. The same number can be used across transactions.
- **Named subaccount** (`NamedSubaccount`) — an account identified within a Workspace by
  an exact ten-byte name from the permitted ASCII alphabet. The name is part of the
  address. A display label can change independently.
- **Regular account** (`Regular`) — an account whose ID has no recognized Trevo keyless
  encoding.

Classification extracts the encoded information. Workspace existence, issuer identity,
signing authority, and access permissions require separate evidence. See the
[security model](security-model.md).

## Byte layout

Identifiers are little-endian. The open part is followed by the trailing bytes of
`blake2b-256(open_part)` until the 32-byte account ID is full.

```text
Workspace primary account: [0..=3] WorkspaceId | [4]=1 | [5..=31] checksum
Numbered subaccount:       [0..=3] WorkspaceId | [4]=2 | [5..=8] NumberedSubaccountId | [9..=31] checksum
Named subaccount:          [0..=3] WorkspaceId | [4]=3 | [5..=14] AccountName | [15..=31] checksum
```

Classification recomputes the checksum selected by byte `[4]`. A mismatch, unknown
discriminant, or name outside the allowed alphabet classifies a valid 32-byte account ID
as `Regular`. That classification indicates the absence of a recognized keyless
encoding.

The Rust crate documentation in `keyless-rust/src/lib.rs` is authoritative for encoding
semantics and the Rust public interface. The generated fixture is the executable
cross-language specification.

## Terms

- **Address** means an SS58 string. Trevo Asset Hub uses SS58 format 5335.
- **Account ID** means the underlying 32 public bytes.
- **Account type** is `Regular`, `Primary`, `NumberedSubaccount`, or `NamedSubaccount`.
- **Workspace ID** (`WorkspaceId`) and **numbered subaccount ID**
  (`NumberedSubaccountId`) are unsigned 32-bit identifiers.
- **Account name** is exactly ten bytes from `0-9 a-z A-Z - #`.
