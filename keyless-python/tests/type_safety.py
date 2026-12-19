"""Compile-only assertions for the public identifier types.

This module is checked by mypy but deliberately does not match unittest's ``test_*``
discovery pattern. The ignored calls must remain type errors: strict mypy enables
``warn_unused_ignores``, so weakening either identifier type makes CI fail.
"""

from trevokeyless import (
    NumberedSubaccountId,
    WorkspaceId,
    decode_numbered_subaccount_account_id,
    decode_workspace_primary_account_id,
    encode_numbered_subaccount_account_id,
    encode_workspace_primary_account_id,
)


def identifier_types_are_not_interchangeable() -> None:
    workspace_id = WorkspaceId(1)
    numbered_subaccount_id = NumberedSubaccountId(2)

    encode_workspace_primary_account_id(workspace_id)
    encode_numbered_subaccount_account_id(workspace_id=workspace_id, numbered_subaccount_id=numbered_subaccount_id)

    encode_workspace_primary_account_id(numbered_subaccount_id)  # type: ignore[arg-type]
    encode_numbered_subaccount_account_id(
        workspace_id=numbered_subaccount_id,  # type: ignore[arg-type]
        numbered_subaccount_id=workspace_id,  # type: ignore[arg-type]
    )

    # A plain int is not an identifier either: the nominal types must be constructed
    # (which is where the u32 range is enforced), not implied.
    encode_workspace_primary_account_id(1)  # type: ignore[arg-type]


def identifier_types_are_usable_as_ints() -> None:
    # The identifiers are int subclasses, so they stay usable in integer contexts.
    workspace_id = WorkspaceId(1)
    plain: int = workspace_id
    _ = plain + 1
    _ = workspace_id.to_bytes(4, byteorder="little")


def decoders_return_the_identifier_types() -> None:
    account_id = encode_workspace_primary_account_id(WorkspaceId(1))
    workspace_id: WorkspaceId = decode_workspace_primary_account_id(account_id)
    encode_workspace_primary_account_id(workspace_id)

    numbered_subaccount_account_id = encode_numbered_subaccount_account_id(
        workspace_id=WorkspaceId(1), numbered_subaccount_id=NumberedSubaccountId(2)
    )
    decoded = decode_numbered_subaccount_account_id(numbered_subaccount_account_id)
    numbered_subaccount_id: NumberedSubaccountId = decoded.numbered_subaccount_id
    encode_numbered_subaccount_account_id(
        workspace_id=decoded.workspace_id, numbered_subaccount_id=numbered_subaccount_id
    )
