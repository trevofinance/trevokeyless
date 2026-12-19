//! Property-style randomized tests over the encode/decode round trips and the classification
//! of arbitrary byte patterns. A deterministic PRNG (fixed seeds, xorshift64*) is used instead
//! of a property-testing dependency, so failures are exactly reproducible and the crate keeps
//! its minimal dependency footprint.
//!
//! The PRNG construction and seeds are shared verbatim with the Python and TypeScript suites,
//! so the three exercise the *same* generated cases and together act as a cross-language
//! differential fuzzer (a reference-sequence test below pins the stream). Keep the construction
//! byte-for-byte identical across the three languages when refactoring — otherwise they
//! silently stop testing the same inputs.

use crate::keyless::*;
use crate::types::*;

/// Deterministic xorshift64* PRNG. Seeds must be non-zero.
struct Rng(u64);

impl Rng {
    fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x >> 12;
        x ^= x << 25;
        x ^= x >> 27;
        self.0 = x;
        x.wrapping_mul(0x2545_F491_4F6C_DD1D)
    }

    fn next_u32(&mut self) -> u32 {
        (self.next_u64() >> 32) as u32
    }

    fn fill(&mut self, buf: &mut [u8]) {
        for chunk in buf.chunks_mut(8) {
            let bytes = self.next_u64().to_le_bytes();
            chunk.copy_from_slice(&bytes[..chunk.len()]);
        }
    }
}

/// The 64 characters allowed in an [`AccountName`].
const CHARSET: &[u8; 64] = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-#";

fn random_name(rng: &mut Rng) -> AccountName {
    let mut bytes = [0u8; 10];
    for byte in &mut bytes {
        // `% 64` takes xorshift64*'s statistically weakest low bits — deliberately
        // kept identical across the Rust/Python/TypeScript property suites and the
        // fixture generator; changing it would desynchronize the shared streams.
        *byte = CHARSET[(rng.next_u64() % 64) as usize];
    }
    AccountName::new(&bytes).expect("generated from the allowed charset")
}

/// Pins the first outputs of seed 0x5EED_0001 — the cross-language reference sequence
/// the Python (`test_prng_matches_the_reference_sequence`) and TypeScript (`PRNG
/// reference sequence`) suites assert against. A porting mistake in the PRNG, or a
/// change to the construction, would silently shift every stream below; this pins the
/// stream in the reference implementation itself so it fails loudly instead.
#[test]
fn prng_matches_the_reference_sequence() {
    let mut rng = Rng(0x5EED_0001);
    assert_eq!(
        [rng.next_u64(), rng.next_u64(), rng.next_u64()],
        [
            0xA2E8_EC67_270A_2376,
            0x44BE_5980_BAE0_D9B9,
            0x3107_6561_BB9C_C917
        ]
    );
}

#[test]
fn prop_primary_roundtrip() {
    let mut rng = Rng(0x5EED_0001);
    let ids = (0..1000).map(|_| rng.next_u32()).chain([0, 1, u32::MAX]);
    for workspace_id in ids.map(WorkspaceId::new) {
        let account = encode_workspace_primary_account(workspace_id);
        assert_eq!(
            decode_account_info(&account),
            BlockchainAccountInfo::Primary {
                account_id: account,
                workspace_id
            }
        );
        assert_eq!(decode_workspace_primary_account(&account), Ok(workspace_id));
        assert_eq!(
            decode_numbered_subaccount(&account),
            Err(KeylessDecodeError::WrongAccountType {
                expected: AccountType::NumberedSubaccount,
                found: AccountType::Primary
            })
        );
        assert_eq!(
            decode_named_subaccount(&account),
            Err(KeylessDecodeError::WrongAccountType {
                expected: AccountType::NamedSubaccount,
                found: AccountType::Primary
            })
        );
        assert!(is_keyless_account(&account));
    }
}

#[test]
fn prop_numbered_subaccount_roundtrip() {
    let mut rng = Rng(0x5EED_0002);
    let ids = (0..1000).map(|_| (rng.next_u32(), rng.next_u32())).chain([
        (0, 0),
        (0, u32::MAX),
        (u32::MAX, 0),
        (u32::MAX, u32::MAX),
    ]);
    for (workspace_id, numbered_subaccount_id) in ids.map(|(workspace, number)| {
        (
            WorkspaceId::new(workspace),
            NumberedSubaccountId::new(number),
        )
    }) {
        let identifiers = NumberedSubaccountIdentifiers::new(workspace_id, numbered_subaccount_id);
        let account = encode_numbered_subaccount(identifiers);
        assert_eq!(
            decode_account_info(&account),
            BlockchainAccountInfo::NumberedSubaccount {
                account_id: account,
                workspace_id,
                numbered_subaccount_id
            }
        );
        assert_eq!(decode_numbered_subaccount(&account), Ok(identifiers));
        assert_eq!(
            decode_workspace_primary_account(&account),
            Err(KeylessDecodeError::WrongAccountType {
                expected: AccountType::Primary,
                found: AccountType::NumberedSubaccount
            })
        );
        assert_eq!(
            decode_named_subaccount(&account),
            Err(KeylessDecodeError::WrongAccountType {
                expected: AccountType::NamedSubaccount,
                found: AccountType::NumberedSubaccount
            })
        );
        assert!(is_keyless_account(&account));
    }
}

#[test]
fn prop_named_subaccount_roundtrip() {
    let mut rng = Rng(0x5EED_0003);
    for _ in 0..1000 {
        let workspace_id = WorkspaceId::new(rng.next_u32());
        let name = random_name(&mut rng);
        let identifiers = NamedSubaccountIdentifiers::new(workspace_id, name);
        let account = encode_named_subaccount(identifiers);
        assert_eq!(
            decode_account_info(&account),
            BlockchainAccountInfo::NamedSubaccount {
                account_id: account,
                workspace_id,
                account_name: name
            }
        );
        assert_eq!(decode_named_subaccount(&account), Ok(identifiers));
        assert_eq!(
            decode_workspace_primary_account(&account),
            Err(KeylessDecodeError::WrongAccountType {
                expected: AccountType::Primary,
                found: AccountType::NamedSubaccount
            })
        );
        assert_eq!(
            decode_numbered_subaccount(&account),
            Err(KeylessDecodeError::WrongAccountType {
                expected: AccountType::NumberedSubaccount,
                found: AccountType::NamedSubaccount
            })
        );
        assert!(is_keyless_account(&account));
    }
}

#[test]
fn prop_decode_arbitrary_bytes_never_panics_and_is_regular() {
    let mut rng = Rng(0x5EED_0004);
    for i in 0..50_000u64 {
        let mut bytes = [0u8; 32];
        rng.fill(&mut bytes);
        // Cycle the discriminant byte through 0..=5 so every match arm of
        // decode_account_info (including the checksum verifications) is exercised.
        bytes[4] = (i % 6) as u8;
        let account = AccountId32::from(bytes);
        assert_eq!(
            decode_account_info(&account),
            BlockchainAccountInfo::Regular {
                account_id: account
            },
            "random bytes must classify as Regular \
             (a checksum match has probability ~2^-136 at best)"
        );
    }
}

#[test]
fn prop_single_byte_corruption_demotes_to_regular() {
    // Corrupting any single byte of a keyless account — open part or checksum — must
    // invalidate it: either the stored checksum no longer matches the open part, or the
    // recomputed checksum no longer matches the stored bytes.
    let mut rng = Rng(0x5EED_0005);
    let accounts = [
        encode_workspace_primary_account(WorkspaceId::new(rng.next_u32())),
        encode_numbered_subaccount(NumberedSubaccountIdentifiers::new(
            WorkspaceId::new(rng.next_u32()),
            NumberedSubaccountId::new(rng.next_u32()),
        )),
        encode_named_subaccount(NamedSubaccountIdentifiers::new(
            WorkspaceId::new(rng.next_u32()),
            random_name(&mut rng),
        )),
    ];
    for account in accounts {
        let original: [u8; 32] = account.into();
        for position in 0..32 {
            let xor = (rng.next_u64() % 255) as u8 + 1; // non-zero
            let mut corrupted = original;
            corrupted[position] ^= xor;
            let corrupted = AccountId32::from(corrupted);
            assert_eq!(
                decode_account_info(&corrupted),
                BlockchainAccountInfo::Regular {
                    account_id: corrupted
                },
                "corrupting byte {position} of {account} must demote it to Regular"
            );
        }
    }
}

#[test]
fn prop_account_name_construction() {
    let mut rng = Rng(0x5EED_0006);
    for _ in 0..500 {
        let name = random_name(&mut rng);
        assert_eq!(AccountName::new(name.as_str().as_bytes()).unwrap(), name);
        assert_eq!(name.as_str().len(), 10);

        // Replacing any character with an out-of-charset byte must be rejected.
        let mut bad = *name.as_bytes();
        bad[(rng.next_u64() % 10) as usize] = b'@';
        assert_eq!(
            AccountName::new(&bad).unwrap_err(),
            AccountNameError::InvalidCharacter
        );
    }
}

#[cfg(feature = "ss58")]
#[test]
fn prop_ss58_roundtrip_random_accounts_and_formats() {
    let mut rng = Rng(0x5EED_0007);
    for _ in 0..500 {
        let mut bytes = [0u8; 32];
        rng.fill(&mut bytes);
        let account = AccountId32::from(bytes);
        let mut format = (rng.next_u64() % 16384) as u16;
        if format == 46 || format == 47 {
            format = 48; // skip the reserved formats
        }
        let address = account.to_ss58check_with_version(format).unwrap();
        assert_eq!(
            AccountId32::from_ss58check_with_version(&address).unwrap(),
            (account, format),
            "SS58 round trip must preserve the account and format {format}"
        );
    }
}
