"""Pins the public surface of the package.

The SS58 codec lives in the private module ``trevokeyless._ss58``; its helpers must not
be reachable under a public name (only its error types are re-exported), and
``__all__`` must stay the complete list of supported names.
"""

import unittest

import trevokeyless


class TestPublicSurface(unittest.TestCase):
    def test_all_is_the_complete_public_surface(self: "TestPublicSurface") -> None:
        expected = {
            "ACCOUNT_ID_LENGTH",
            "ACCOUNT_NAME_LENGTH",
            "WORKSPACE_PRIMARY_ACCOUNT_IDENTIFIER",
            "NUMBERED_SUBACCOUNT_IDENTIFIER",
            "NAMED_SUBACCOUNT_IDENTIFIER",
            "SS58_FORMAT_TREVO_ASSET_HUB",
            "SS58_MAX_ADDRESS_LENGTH",
            "U32_MAX",
            "__version__",
            "AccountName",
            "AccountNameError",
            "AccountNameErrorKind",
            "AccountType",
            "AccountTypeMismatchError",
            "WorkspaceId",
            "WorkspacePrimaryAccountInfo",
            "BlockchainAccountId",
            "BlockchainAddress",
            "BlockchainAccountInfo",
            "DecodedAddressWithFormat",
            "DecodedNumberedSubaccountAddress",
            "DecodedNamedSubaccountAddress",
            "NamedSubaccountInfo",
            "NotAnAddressError",
            "ParseAccountIdError",
            "RegularAccountInfo",
            "SS58Format",
            "Ss58Error",
            "Ss58ErrorKind",
            "Ss58FormatMismatchError",
            "NumberedSubaccountId",
            "NumberedSubaccountInfo",
            "decode_account_id",
            "decode_address",
            "decode_address_with_format",
            "decode_workspace_primary_account_id",
            "decode_workspace_primary_address",
            "decode_named_subaccount_account_id",
            "decode_named_subaccount_address",
            "decode_numbered_subaccount_account_id",
            "decode_numbered_subaccount_address",
            "encode_address",
            "encode_workspace_primary_account_id",
            "encode_workspace_primary_address",
            "encode_named_subaccount_account_id",
            "encode_named_subaccount_address",
            "encode_numbered_subaccount_account_id",
            "encode_numbered_subaccount_address",
            "is_account_name",
            "is_workspace_id",
            "is_keyless_account_id",
            "is_keyless_address",
            "is_numbered_subaccount_id",
        }
        self.assertEqual(set(trevokeyless.__all__), expected)
        for name in trevokeyless.__all__:
            self.assertTrue(hasattr(trevokeyless, name), f"__all__ contains unresolvable name {name!r}")

    def test_exported_constant_values(self: "TestPublicSurface") -> None:
        # The values are part of the public API (callers size buffers and validate
        # inputs against them); pinning them here keeps a drift in the source from
        # passing while every other test re-declares its own literals.
        self.assertEqual(trevokeyless.ACCOUNT_ID_LENGTH, 32)
        self.assertEqual(trevokeyless.ACCOUNT_NAME_LENGTH, 10)
        self.assertEqual(trevokeyless.SS58_FORMAT_TREVO_ASSET_HUB, 5335)
        self.assertEqual(trevokeyless.SS58_MAX_ADDRESS_LENGTH, 50)
        self.assertEqual(trevokeyless.U32_MAX, 4294967295)
        # The byte-[4] account type discriminants, under the same names as the Rust
        # constants; they equal the corresponding AccountType values.
        self.assertEqual(trevokeyless.WORKSPACE_PRIMARY_ACCOUNT_IDENTIFIER, trevokeyless.AccountType.Primary.value)
        self.assertEqual(trevokeyless.NUMBERED_SUBACCOUNT_IDENTIFIER, trevokeyless.AccountType.NumberedSubaccount.value)
        self.assertEqual(trevokeyless.NAMED_SUBACCOUNT_IDENTIFIER, trevokeyless.AccountType.NamedSubaccount.value)

    def test_identifier_types_validate(self: "TestPublicSurface") -> None:
        # WorkspaceId / NumberedSubaccountId are validating int subclasses, not identity
        # functions: constructing one out of range fails at the construction site, like
        # the TypeScript workspaceId() / numberedSubaccountId() factories.
        for identifier in (trevokeyless.WorkspaceId, trevokeyless.NumberedSubaccountId):
            with self.subTest(identifier=identifier.__name__):
                self.assertEqual(identifier(7), 7)
                self.assertIsInstance(identifier(7), int)
                self.assertEqual(identifier(trevokeyless.U32_MAX), trevokeyless.U32_MAX)
                with self.assertRaises(ValueError):
                    identifier(-1)
                with self.assertRaises(ValueError):
                    identifier(trevokeyless.U32_MAX + 1)
                with self.assertRaises(TypeError):
                    identifier(True)
                with self.assertRaises(TypeError):
                    identifier("1")  # type: ignore[arg-type]

    def test_ss58_codec_module_is_private(self: "TestPublicSurface") -> None:
        # The SS58 codec helpers intentionally have no public name; only the error
        # types (Ss58Error, Ss58ErrorKind) defined alongside them are public.
        self.assertFalse(hasattr(trevokeyless, "ss58"))
        self.assertNotIn("ss58", trevokeyless.__all__)
        self.assertNotIn("_ss58", trevokeyless.__all__)
        self.assertNotIn("ss58_decode", trevokeyless.__all__)
        self.assertNotIn("ss58_encode", trevokeyless.__all__)


if __name__ == "__main__":
    unittest.main()
