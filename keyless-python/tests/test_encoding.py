import unittest
from hashlib import blake2b

import trevokeyless
from trevokeyless._ss58 import ss58_encode


class TestKeylessAddresses(unittest.TestCase):
    def test_workspace_primary_address(self: "TestKeylessAddresses") -> None:
        ss58_format = 5335

        workspace_id = trevokeyless.WorkspaceId(123)
        account_id = "0x7b00000001293833058fc7db52fc03f6ce344bca98bd7825ff747743f1ff63e2"
        blockchain_address = "ttowKp8AmQuGfbBGikG2pbdYNnErhHRaLrdktJeZEfJVeVnTp"

        ###

        encoded_address = trevokeyless.encode_workspace_primary_address(workspace_id, ss58_format=ss58_format)
        self.assertEqual(
            encoded_address,
            blockchain_address,
            "Workspace ID must encode to the address of the Workspace primary account.",
        )

        decoded_workspace_id = trevokeyless.decode_workspace_primary_address(
            blockchain_address, ss58_format=ss58_format
        )
        self.assertEqual(
            decoded_workspace_id,
            workspace_id,
            "The address of the Workspace primary account must decode to the Workspace ID.",
        )

        decoded_address_info = trevokeyless.decode_address(blockchain_address, ss58_format=ss58_format)
        expected_address_info = trevokeyless.WorkspacePrimaryAccountInfo(
            address=blockchain_address,
            account_id=account_id,
            workspace_id=workspace_id,
        )
        self.assertEqual(
            decoded_address_info,
            expected_address_info,
            "The address must classify as the Workspace primary account.",
        )

    def test_numbered_subaccount_address(self: "TestKeylessAddresses") -> None:
        ss58_format = 5335

        workspace_id = trevokeyless.WorkspaceId(123)
        numbered_subaccount_id = trevokeyless.NumberedSubaccountId(456)
        account_id = "0x7b00000002c801000033399aeb61b087f1a20a58c41ea5ff1b7bfb2fda27bfc0"
        blockchain_address = "ttowKp8AmjjQh4GoN7xMiQWwVyyrU1Pu7GRf5HxFmV5t43TXG"

        ###

        encoded_address = trevokeyless.encode_numbered_subaccount_address(
            workspace_id=workspace_id,
            numbered_subaccount_id=numbered_subaccount_id,
            ss58_format=ss58_format,
        )
        self.assertEqual(
            encoded_address,
            blockchain_address,
            "The Workspace ID and numbered subaccount ID must encode to the numbered subaccount address.",
        )

        numbered_subaccount_address_data = trevokeyless.decode_numbered_subaccount_address(
            encoded_address, ss58_format=ss58_format
        )
        self.assertEqual(
            numbered_subaccount_address_data,
            (workspace_id, numbered_subaccount_id),
            "The numbered subaccount address must decode to the Workspace ID and numbered subaccount ID.",
        )
        # Access the NamedTuple fields by name.
        self.assertEqual(numbered_subaccount_address_data.workspace_id, workspace_id)
        self.assertEqual(numbered_subaccount_address_data.numbered_subaccount_id, numbered_subaccount_id)

        decoded_address_info = trevokeyless.decode_address(encoded_address, ss58_format=ss58_format)
        expected_address_info = trevokeyless.NumberedSubaccountInfo(
            address=blockchain_address,
            account_id=account_id,
            workspace_id=workspace_id,
            numbered_subaccount_id=numbered_subaccount_id,
        )
        self.assertEqual(
            decoded_address_info,
            expected_address_info,
            "The address must classify as the numbered subaccount.",
        )

    def test_named_subaccount_address(self: "TestKeylessAddresses") -> None:
        ss58_format = 5335

        workspace_id = trevokeyless.WorkspaceId(123)
        account_name = trevokeyless.AccountName("example123")
        account_id = "0x7b000000036578616d706c653132330a72315aba532de9903c05a71e7d2d0409"
        blockchain_address = "ttowKp8Amrt2FQ2eNdsbMsW2EEeEsEmsT8KHLvPhVppp9zs8k"

        ###

        encoded_address = trevokeyless.encode_named_subaccount_address(
            workspace_id=workspace_id,
            account_name=account_name,
            ss58_format=ss58_format,
        )
        self.assertEqual(
            encoded_address,
            blockchain_address,
            "The Workspace ID and account name must encode to the named subaccount address.",
        )

        named_subaccount_address_data = trevokeyless.decode_named_subaccount_address(
            encoded_address, ss58_format=ss58_format
        )
        self.assertEqual(
            named_subaccount_address_data,
            (workspace_id, account_name),
            "The named subaccount address must decode to the Workspace ID and account name.",
        )
        # Access the NamedTuple fields by name.
        self.assertEqual(named_subaccount_address_data.workspace_id, workspace_id)
        self.assertEqual(named_subaccount_address_data.account_name, account_name)

        decoded_address_info = trevokeyless.decode_address(encoded_address, ss58_format=ss58_format)
        expected_address_info = trevokeyless.NamedSubaccountInfo(
            address=blockchain_address,
            account_id=account_id,
            workspace_id=workspace_id,
            account_name=account_name,
        )
        self.assertEqual(
            decoded_address_info,
            expected_address_info,
            "The address must classify as the named subaccount.",
        )

    def test_named_subaccount_address_with_invalid_charset_decodes_as_regular(self: "TestKeylessAddresses") -> None:
        ss58_format = 5335

        # Anyone can construct an account id that carries a valid checksum over arbitrary
        # name bytes - no private key is needed. Such an address must decode as Regular,
        # not as a named subaccount with a malformed name (and must not raise UnicodeDecodeError).
        invalid_names = [
            b"\x00nvalid123",  # control character
            b"\xffnvalid123",  # not valid UTF-8
            b"invalid@12",  # printable ASCII outside the allowed set
        ]
        for invalid_name_bytes in invalid_names:
            open_part = (
                (1).to_bytes(4, byteorder="little")
                + bytes([trevokeyless.AccountType.NamedSubaccount.value])
                + invalid_name_bytes
            )
            checksum = blake2b(open_part, digest_size=32).digest()
            account_id_bytes = open_part + checksum[len(open_part) :]
            address = ss58_encode(account_id_bytes, ss58_format)

            decoded_address_info = trevokeyless.decode_address(address, ss58_format=ss58_format)
            self.assertEqual(
                decoded_address_info.account_type,
                trevokeyless.AccountType.Regular,
                f"An address with invalid account name bytes {invalid_name_bytes!r} must classify as Regular.",
            )
            self.assertIsInstance(decoded_address_info, trevokeyless.RegularAccountInfo)
            self.assertFalse(hasattr(decoded_address_info, "workspace_id"))
            self.assertFalse(hasattr(decoded_address_info, "account_name"))

            with self.assertRaisesRegex(
                ValueError,
                "^Provided address is not a NamedSubaccount address but is a Regular address$",
                msg="The named subaccount decoder must reject an address with invalid account name bytes.",
            ):
                trevokeyless.decode_named_subaccount_address(address, ss58_format=ss58_format)

    def test_mismatch_of_account_type(self: "TestKeylessAddresses") -> None:
        ss58_format = 5335

        # Alice
        account_id = "0xd43593c715fdd31c61141abd04a99fd6822c8558854ccde39a5684e7a56da27d"
        regular_address = "ttqxHzRJmmjFBcE7Lb5Xs4GNMq2gFSt28JyvTEqjhqzE9EGP4"

        ###

        with self.assertRaisesRegex(
            ValueError,
            "^Provided address is not a Primary address but is a Regular address$",
            msg="The Workspace primary account decoder must reject an address classified as Regular.",
        ):
            trevokeyless.decode_workspace_primary_address(regular_address, ss58_format=ss58_format)

        with self.assertRaisesRegex(
            ValueError,
            "^Provided address is not a NumberedSubaccount address but is a Regular address$",
            msg="The numbered subaccount decoder must reject an address classified as Regular.",
        ):
            trevokeyless.decode_numbered_subaccount_address(regular_address, ss58_format=ss58_format)

        with self.assertRaisesRegex(
            ValueError,
            "^Provided address is not a NamedSubaccount address but is a Regular address$",
            msg="The named subaccount decoder must reject an address classified as Regular.",
        ):
            trevokeyless.decode_named_subaccount_address(regular_address, ss58_format=ss58_format)

        address_data = trevokeyless.decode_address(regular_address, ss58_format=ss58_format)
        self.assertEqual(
            address_data,
            trevokeyless.RegularAccountInfo(
                address=regular_address,
                account_id=account_id,
            ),
            "Decoding of regular address to address info failed.",
        )


if __name__ == "__main__":
    unittest.main()
