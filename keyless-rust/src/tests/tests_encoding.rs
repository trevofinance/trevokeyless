use crate::keyless::*;
use crate::types::*;

fn account_id_from_str(account_id_str: &str) -> AccountId32 {
    let account_id_array: [u8; 32] = array_bytes::Dehexify::dehexify(account_id_str).unwrap();

    AccountId32::from(account_id_array)
}

#[test]
fn test_workspace_primary_account() {
    let workspace_id = WorkspaceId::new(123);
    let account_id =
        account_id_from_str("7b00000001293833058fc7db52fc03f6ce344bca98bd7825ff747743f1ff63e2");

    // ******************************** //

    let encoded_account_id = encode_workspace_primary_account(workspace_id);
    assert_eq!(
        encoded_account_id, account_id,
        "Workspace ID must derive the Workspace primary account."
    );

    let decoded_workspace_id = decode_workspace_primary_account(&account_id);
    assert_eq!(
        decoded_workspace_id.unwrap(),
        workspace_id,
        "Decoding the Workspace primary account must recover the Workspace ID."
    );

    let decoded_account_info = decode_account_info(&account_id);
    assert_eq!(
        decoded_account_info,
        BlockchainAccountInfo::Primary {
            account_id,
            workspace_id
        },
        "The account ID must classify as the Workspace primary account."
    );

    #[cfg(feature = "ss58")]
    {
        let blockchain_account = "ttowKp8AmQuGfbBGikG2pbdYNnErhHRaLrdktJeZEfJVeVnTp";
        assert_eq!(
            account_id.to_ss58check(),
            blockchain_account,
            "The Workspace primary account must encode to the expected SS58 address."
        );
        assert_eq!(
            AccountId32::from_ss58check(blockchain_account).unwrap(),
            account_id,
            "The SS58 address must decode to the Workspace primary account ID."
        );
    }
}

#[test]
fn test_numbered_subaccount() {
    let workspace_id = WorkspaceId::new(123);
    let numbered_subaccount_id = NumberedSubaccountId::new(456);
    let account_id =
        account_id_from_str("7b00000002c801000033399aeb61b087f1a20a58c41ea5ff1b7bfb2fda27bfc0");

    // ******************************** //

    let identifiers = NumberedSubaccountIdentifiers::new(workspace_id, numbered_subaccount_id);
    let encoded_account_id = encode_numbered_subaccount(identifiers);
    assert_eq!(
        encoded_account_id, account_id,
        "Couldn't encode numbered subaccount ID to numbered subaccount."
    );

    let decoded_ids = decode_numbered_subaccount(&account_id);
    assert_eq!(
        decoded_ids.unwrap(),
        NumberedSubaccountIdentifiers {
            workspace_id,
            numbered_subaccount_id
        },
        "Couldn't decode numbered subaccount to numbered subaccount ID."
    );

    let decoded_account_info = decode_account_info(&account_id);
    assert_eq!(
        decoded_account_info,
        BlockchainAccountInfo::NumberedSubaccount {
            account_id,
            workspace_id,
            numbered_subaccount_id
        },
        "Couldn't decode numbered subaccount to account info."
    );

    #[cfg(feature = "ss58")]
    {
        let blockchain_account = "ttowKp8AmjjQh4GoN7xMiQWwVyyrU1Pu7GRf5HxFmV5t43TXG";
        assert_eq!(
            account_id.to_ss58check(),
            blockchain_account,
            "Couldn't encode numbered subaccount to SS58 address."
        );
        assert_eq!(
            AccountId32::from_ss58check(blockchain_account).unwrap(),
            account_id,
            "Couldn't decode SS58 address to numbered subaccount."
        );
    }
}

#[test]
fn test_named_subaccount() {
    let workspace_id = WorkspaceId::new(123);
    let account_name = AccountName::new(b"example123").unwrap();
    let account_id =
        account_id_from_str("7b000000036578616d706c653132330a72315aba532de9903c05a71e7d2d0409");

    // ******************************** //

    let encoded_account_id =
        encode_named_subaccount(NamedSubaccountIdentifiers::new(workspace_id, account_name));
    assert_eq!(
        encoded_account_id, account_id,
        "The Workspace ID and account name must derive the named subaccount."
    );

    let decoded_identifiers = decode_named_subaccount(&account_id);
    assert_eq!(
        decoded_identifiers.unwrap(),
        NamedSubaccountIdentifiers {
            workspace_id,
            account_name
        },
        "Decoding the named subaccount must recover the Workspace ID and account name."
    );

    let decoded_account_info = decode_account_info(&account_id);
    assert_eq!(
        decoded_account_info,
        BlockchainAccountInfo::NamedSubaccount {
            account_id,
            workspace_id,
            account_name
        },
        "Couldn't decode named subaccount to account info."
    );

    #[cfg(feature = "ss58")]
    {
        let blockchain_account = "ttowKp8Amrt2FQ2eNdsbMsW2EEeEsEmsT8KHLvPhVppp9zs8k";
        assert_eq!(
            account_id.to_ss58check(),
            blockchain_account,
            "Couldn't encode named subaccount to SS58 address."
        );
        assert_eq!(
            AccountId32::from_ss58check(blockchain_account).unwrap(),
            account_id,
            "Couldn't decode SS58 address to named subaccount."
        );
    }
}

#[test]
fn test_boundary_values() {
    // WorkspaceId = 0
    let account = encode_workspace_primary_account(WorkspaceId::new(0));
    assert_eq!(
        decode_workspace_primary_account(&account).unwrap(),
        WorkspaceId::new(0)
    );

    // WorkspaceId = u32::MAX
    let account = encode_workspace_primary_account(WorkspaceId::new(u32::MAX));
    assert_eq!(
        decode_workspace_primary_account(&account).unwrap(),
        WorkspaceId::new(u32::MAX)
    );

    // NumberedSubaccountId = 0
    let account = encode_numbered_subaccount(NumberedSubaccountIdentifiers::new(
        WorkspaceId::new(0),
        NumberedSubaccountId::new(0),
    ));
    assert_eq!(
        decode_numbered_subaccount(&account).unwrap(),
        NumberedSubaccountIdentifiers {
            workspace_id: WorkspaceId::new(0),
            numbered_subaccount_id: NumberedSubaccountId::new(0)
        }
    );

    // NumberedSubaccountId = u32::MAX, WorkspaceId = u32::MAX
    let account = encode_numbered_subaccount(NumberedSubaccountIdentifiers::new(
        WorkspaceId::new(u32::MAX),
        NumberedSubaccountId::new(u32::MAX),
    ));
    assert_eq!(
        decode_numbered_subaccount(&account).unwrap(),
        NumberedSubaccountIdentifiers {
            workspace_id: WorkspaceId::new(u32::MAX),
            numbered_subaccount_id: NumberedSubaccountId::new(u32::MAX)
        }
    );
}

#[test]
fn test_boundary_values_named_subaccount() {
    let name = AccountName::new(b"0000000000").unwrap();

    // WorkspaceId = 0
    let account =
        encode_named_subaccount(NamedSubaccountIdentifiers::new(WorkspaceId::new(0), name));
    assert_eq!(
        decode_named_subaccount(&account).unwrap(),
        NamedSubaccountIdentifiers {
            workspace_id: WorkspaceId::new(0),
            account_name: name
        }
    );

    // WorkspaceId = u32::MAX
    let account = encode_named_subaccount(NamedSubaccountIdentifiers::new(
        WorkspaceId::new(u32::MAX),
        name,
    ));
    assert_eq!(
        decode_named_subaccount(&account).unwrap(),
        NamedSubaccountIdentifiers {
            workspace_id: WorkspaceId::new(u32::MAX),
            account_name: name
        }
    );
}

#[test]
fn test_mismatch_of_account_type() {
    let account_aa = encode_workspace_primary_account(WorkspaceId::new(1));
    assert_eq!(
        decode_numbered_subaccount(&account_aa).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::NumberedSubaccount,
            found: AccountType::Primary
        },
        "The numbered subaccount decoder must reject a Workspace primary account"
    );
    assert_eq!(
        decode_named_subaccount(&account_aa).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::NamedSubaccount,
            found: AccountType::Primary
        },
        "The named subaccount decoder must reject a Workspace primary account"
    );

    let account_ta = encode_numbered_subaccount(NumberedSubaccountIdentifiers::new(
        WorkspaceId::new(1),
        NumberedSubaccountId::new(0),
    ));
    assert_eq!(
        decode_workspace_primary_account(&account_ta).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::Primary,
            found: AccountType::NumberedSubaccount
        },
        "numbered subaccount can not be considered as a Workspace primary account"
    );
    assert_eq!(
        decode_named_subaccount(&account_ta).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::NamedSubaccount,
            found: AccountType::NumberedSubaccount
        },
        "numbered subaccount can not be considered as a named subaccount"
    );

    let account_named_subaccount = encode_named_subaccount(NamedSubaccountIdentifiers::new(
        WorkspaceId::new(1),
        AccountName::new(b"test123456").unwrap(),
    ));
    assert_eq!(
        decode_workspace_primary_account(&account_named_subaccount).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::Primary,
            found: AccountType::NamedSubaccount
        },
        "named subaccount can not be considered as a Workspace primary account"
    );
    assert_eq!(
        decode_numbered_subaccount(&account_named_subaccount).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::NumberedSubaccount,
            found: AccountType::NamedSubaccount
        },
        "named subaccount can not be considered as a numbered subaccount"
    );

    // A regular account is reported as Regular by all typed decoders.
    let regular = AccountId32::from([0u8; 32]);
    assert_eq!(
        decode_workspace_primary_account(&regular).unwrap_err(),
        KeylessDecodeError::WrongAccountType {
            expected: AccountType::Primary,
            found: AccountType::Regular
        },
        "Regular account can not be considered as a Workspace primary account"
    );
}

#[test]
fn test_is_keyless_account() {
    assert!(
        is_keyless_account(&encode_workspace_primary_account(WorkspaceId::new(1))),
        "The Workspace primary account must be keyless"
    );
    assert!(
        is_keyless_account(&encode_numbered_subaccount(
            NumberedSubaccountIdentifiers::new(WorkspaceId::new(1), NumberedSubaccountId::new(2))
        )),
        "numbered subaccount must be keyless"
    );
    assert!(
        is_keyless_account(&encode_named_subaccount(NamedSubaccountIdentifiers::new(
            WorkspaceId::new(1),
            AccountName::new(b"test123456").unwrap()
        ))),
        "named subaccount must be keyless"
    );

    // A zeroed account has no valid keyless discriminant → Regular
    assert!(
        !is_keyless_account(&AccountId32::from([0u8; 32])),
        "Zeroed account must not be keyless"
    );

    // Tampered checksum → Regular.
    // Byte 10 is in the checksum region of a Workspace primary account (open part is [0..5]).
    let mut bytes: [u8; 32] = encode_workspace_primary_account(WorkspaceId::new(1)).into();
    bytes[10] ^= 0xFF;
    assert!(
        !is_keyless_account(&AccountId32::from(bytes)),
        "Tampered account must not be keyless"
    );
}

#[test]
fn test_tampered_checksum_falls_back_to_regular() {
    // Flip one byte in the checksum region of each account type and verify that
    // decode_account_info returns Regular (i.e. the integrity check rejects the account).

    let mut bytes: [u8; 32] = encode_workspace_primary_account(WorkspaceId::new(42)).into();
    bytes[10] ^= 0xFF; // corrupt a checksum byte (open part is [0..5], checksum starts at [5])
    assert_eq!(
        decode_account_info(&AccountId32::from(bytes)),
        BlockchainAccountInfo::Regular {
            account_id: AccountId32::from(bytes)
        },
        "Tampered Primary checksum must decode as Regular"
    );

    let mut bytes: [u8; 32] = encode_numbered_subaccount(NumberedSubaccountIdentifiers::new(
        WorkspaceId::new(42),
        NumberedSubaccountId::new(7),
    ))
    .into();
    bytes[15] ^= 0xFF; // corrupt a checksum byte (open part is [0..9], checksum starts at [9])
    assert_eq!(
        decode_account_info(&AccountId32::from(bytes)),
        BlockchainAccountInfo::Regular {
            account_id: AccountId32::from(bytes)
        },
        "Tampered numbered subaccount checksum must decode as Regular"
    );

    let mut bytes: [u8; 32] = encode_named_subaccount(NamedSubaccountIdentifiers::new(
        WorkspaceId::new(42),
        AccountName::new(b"test123456").unwrap(),
    ))
    .into();
    bytes[20] ^= 0xFF; // corrupt a checksum byte (open part is [0..15], checksum starts at [15])
    assert_eq!(
        decode_account_info(&AccountId32::from(bytes)),
        BlockchainAccountInfo::Regular {
            account_id: AccountId32::from(bytes)
        },
        "Tampered named subaccount checksum must decode as Regular"
    );
}

#[test]
fn test_named_subaccount_decode_invalid_charset_falls_back_to_regular() {
    // Construct a named subaccount with a valid checksum but name bytes that contain a character
    // outside VALID_CHARS (0x00 = null byte). This exercises the fall-through in
    // decode_account_info that returns Regular when AccountName::try_from fails.
    let mut open_part = [0u8; 15];
    open_part[0..4].copy_from_slice(&1u32.to_le_bytes()); // WorkspaceId = 1
    open_part[4] = NAMED_SUBACCOUNT_IDENTIFIER;
    // Place a null byte at position 5 — not in the allowed charset.
    open_part[5..15].copy_from_slice(b"\x00nvalid123");

    let hash = blake2_256(&open_part);
    let mut account_bytes = [0u8; 32];
    account_bytes[0..15].copy_from_slice(&open_part);
    account_bytes[15..32].copy_from_slice(&hash[15..32]);

    let account = AccountId32::from(account_bytes);
    assert_eq!(
        decode_account_info(&account),
        BlockchainAccountInfo::Regular {
            account_id: account
        },
        "named subaccount with valid checksum but invalid charset must decode as Regular"
    );
    assert!(!is_keyless_account(&account));
}

#[test]
fn test_blockchain_account_info_methods() {
    let workspace_id = WorkspaceId::new(42);
    let numbered_subaccount_id = NumberedSubaccountId::new(7);
    let name = AccountName::new(b"hot-wallet").unwrap();

    let primary = encode_workspace_primary_account(workspace_id);
    let numbered_subaccount = encode_numbered_subaccount(NumberedSubaccountIdentifiers::new(
        workspace_id,
        numbered_subaccount_id,
    ));
    let named_subaccount =
        encode_named_subaccount(NamedSubaccountIdentifiers::new(workspace_id, name));
    let regular_account = AccountId32::from([0u8; 32]);

    // account_id()
    assert_eq!(decode_account_info(&primary).account_id(), primary);
    assert_eq!(
        decode_account_info(&numbered_subaccount).account_id(),
        numbered_subaccount
    );
    assert_eq!(
        decode_account_info(&named_subaccount).account_id(),
        named_subaccount
    );
    assert_eq!(
        decode_account_info(&regular_account).account_id(),
        regular_account
    );

    // workspace_id()
    assert_eq!(
        decode_account_info(&primary).workspace_id(),
        Some(workspace_id)
    );
    assert_eq!(
        decode_account_info(&numbered_subaccount).workspace_id(),
        Some(workspace_id)
    );
    assert_eq!(
        decode_account_info(&named_subaccount).workspace_id(),
        Some(workspace_id)
    );
    assert_eq!(decode_account_info(&regular_account).workspace_id(), None);

    // account_type()
    assert_eq!(
        decode_account_info(&primary).account_type(),
        AccountType::Primary
    );
    assert_eq!(
        decode_account_info(&numbered_subaccount).account_type(),
        AccountType::NumberedSubaccount
    );
    assert_eq!(
        decode_account_info(&named_subaccount).account_type(),
        AccountType::NamedSubaccount
    );
    assert_eq!(
        decode_account_info(&regular_account).account_type(),
        AccountType::Regular
    );

    // numbered_subaccount_id()
    assert_eq!(
        decode_account_info(&numbered_subaccount).numbered_subaccount_id(),
        Some(numbered_subaccount_id)
    );
    assert_eq!(decode_account_info(&primary).numbered_subaccount_id(), None);
    assert_eq!(
        decode_account_info(&named_subaccount).numbered_subaccount_id(),
        None
    );
    assert_eq!(
        decode_account_info(&regular_account).numbered_subaccount_id(),
        None
    );

    // account_name()
    assert_eq!(
        decode_account_info(&named_subaccount).account_name(),
        Some(name)
    );
    assert_eq!(decode_account_info(&primary).account_name(), None);
    assert_eq!(
        decode_account_info(&numbered_subaccount).account_name(),
        None
    );
    assert_eq!(decode_account_info(&regular_account).account_name(), None);

    // is_keyless_account()
    assert!(decode_account_info(&primary).is_keyless_account());
    assert!(decode_account_info(&numbered_subaccount).is_keyless_account());
    assert!(decode_account_info(&named_subaccount).is_keyless_account());
    assert!(!decode_account_info(&regular_account).is_keyless_account());
}

#[test]
fn test_decode_regular_account() {
    // Zeroed account: byte [4] = 0, which is not a known discriminant.
    let account = AccountId32::from([0u8; 32]);
    assert_eq!(
        decode_account_info(&account),
        BlockchainAccountInfo::Regular {
            account_id: account
        },
        "Zeroed account must decode as Regular"
    );

    // Account with an unknown discriminant (4) at byte [4].
    let mut bytes = [0u8; 32];
    bytes[4] = 4;
    let account = AccountId32::from(bytes);
    assert_eq!(
        decode_account_info(&account),
        BlockchainAccountInfo::Regular {
            account_id: account
        },
        "Unknown discriminant must decode as Regular"
    );
}
