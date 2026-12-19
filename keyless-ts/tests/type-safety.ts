/** Compile-only assertions for identifier brands and decoded discriminated unions. */
import type { BlockchainAccountInfo, RegularAccountInfo } from "../src/keyless";
import {
  AccountType,
  accountName,
  workspaceId,
  decodeAccountId,
  decodeAddress,
  encodeWorkspacePrimaryAccountId,
  encodeWorkspacePrimaryAddress,
  encodeNamedSubaccountAddress,
  encodeNumberedSubaccountAddress,
  numberedSubaccountId,
} from "../src/keyless";

const workspace = workspaceId(123);
const subaccountNumber = numberedSubaccountId(7);
const name = accountName("Treasury-1");

encodeWorkspacePrimaryAddress({ workspaceId: workspace });
encodeNumberedSubaccountAddress({
  workspaceId: workspace,
  numberedSubaccountId: subaccountNumber,
});
encodeNamedSubaccountAddress({ workspaceId: workspace, accountName: name });

encodeNamedSubaccountAddress({
  workspaceId: workspace,
  // @ts-expect-error An unvalidated string must not be accepted as an AccountName.
  accountName: "Treasury-1",
});

// @ts-expect-error A NumberedSubaccountId must not be accepted as a WorkspaceId.
encodeWorkspacePrimaryAddress({ workspaceId: subaccountNumber });
encodeNumberedSubaccountAddress({
  // @ts-expect-error Object fields preserve the distinct WorkspaceId brand.
  workspaceId: subaccountNumber,
  // @ts-expect-error Object fields preserve the distinct NumberedSubaccountId brand.
  numberedSubaccountId: workspace,
});

const regular: RegularAccountInfo = {
  address: null,
  accountId: `0x${"00".repeat(32)}`,
  accountType: AccountType.Regular,
};

// @ts-expect-error Decoded values are immutable.
regular.accountId = "0xdeadbeef";

const invalidRegular: RegularAccountInfo = {
  address: null,
  accountId: `0x${"00".repeat(32)}`,
  accountType: AccountType.Regular,
  // @ts-expect-error Regular account info cannot carry a Workspace ID.
  workspaceId: workspace,
};
void invalidRegular;

declare const decoded: BlockchainAccountInfo;
if (decoded.accountType === AccountType.Primary) {
  void decoded.workspaceId;
  // @ts-expect-error A Primary variant cannot carry a numbered subaccount ID.
  void decoded.numberedSubaccountId;
}

// The address is a hard invariant of the entry point, not something callers test for.
// decodeAddress always has one; decodeAccountId never does.
const fromAddress = decodeAddress(
  encodeWorkspacePrimaryAddress({ workspaceId: workspace }),
);
// No null check, and no non-null assertion, is needed: it is a string.
const addressLength: number = fromAddress.address.length;
void addressLength;

const fromAccountId = decodeAccountId(
  encodeWorkspacePrimaryAccountId({ workspaceId: workspace }),
);
// ...and here it is always null, so reading a string property off it is an error.
// @ts-expect-error decodeAccountId results never carry an address.
void fromAccountId.address.length;
