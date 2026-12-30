import { blake2b } from "@noble/hashes/blake2.js";
import { ss58Encode } from "../src/ss58";
import {
  encodeWorkspacePrimaryAddress,
  encodeNumberedSubaccountAddress,
  encodeNamedSubaccountAddress,
  AccountType,
  AccountTypeMismatchError,
  BlockchainAccountInfo,
  decodeWorkspacePrimaryAddress,
  decodeNumberedSubaccountAddress,
  decodeNamedSubaccountAddress,
  decodeAddress,
  accountName,
  workspaceId,
  numberedSubaccountId,
} from "../src/keyless";

describe("Primary", () => {
  const ss58_format = 5335;

  const workspace_id = workspaceId(123);
  const account_id =
    "0x7b00000001293833058fc7db52fc03f6ce344bca98bd7825ff747743f1ff63e2";
  const blockchain_address =
    "ttowKp8AmQuGfbBGikG2pbdYNnErhHRaLrdktJeZEfJVeVnTp";

  it("encodes the address of the Workspace primary account", () => {
    const encoded_address = encodeWorkspacePrimaryAddress({
      workspaceId: workspace_id,
      ss58Format: ss58_format,
    });
    expect(encoded_address).toEqual(blockchain_address);
  });

  it("recovers the Workspace ID from the address of its primary account", () => {
    const decoded_workspace_id = decodeWorkspacePrimaryAddress(
      blockchain_address,
      ss58_format,
    );
    expect(decoded_workspace_id).toEqual(workspace_id);
  });

  it("classifies the Workspace primary account from its address", () => {
    const decoded_info = decodeAddress(blockchain_address, ss58_format);
    const expected_info: BlockchainAccountInfo = {
      address: blockchain_address,
      accountId: account_id,
      accountType: AccountType.Primary,
      workspaceId: workspace_id,
    };
    expect(decoded_info).toEqual(expected_info);
  });
});

describe("NumberedSubaccount", () => {
  const ss58_format = 5335;

  const workspace_id = workspaceId(123);
  const numbered_subaccount_id = numberedSubaccountId(456);
  const account_id =
    "0x7b00000002c801000033399aeb61b087f1a20a58c41ea5ff1b7bfb2fda27bfc0";
  const blockchain_address =
    "ttowKp8AmjjQh4GoN7xMiQWwVyyrU1Pu7GRf5HxFmV5t43TXG";

  it("encodes a numbered subaccount address", () => {
    const encoded_address = encodeNumberedSubaccountAddress({
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
      ss58Format: ss58_format,
    });
    expect(encoded_address).toEqual(blockchain_address);
  });

  it("recovers both IDs from a numbered subaccount address", () => {
    const decoded_ids = decodeNumberedSubaccountAddress(
      blockchain_address,
      ss58_format,
    );
    expect(decoded_ids).toEqual({
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
    });
  });

  it("classifies the numbered subaccount from its address", () => {
    const decoded_info = decodeAddress(blockchain_address, ss58_format);
    const expected_info: BlockchainAccountInfo = {
      address: blockchain_address,
      accountId: account_id,
      accountType: AccountType.NumberedSubaccount,
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
    };
    expect(decoded_info).toEqual(expected_info);
  });
});

describe("NamedSubaccount", () => {
  const ss58_format = 5335;

  const workspace_id = workspaceId(123);
  const name = accountName("example123");
  const account_id =
    "0x7b000000036578616d706c653132330a72315aba532de9903c05a71e7d2d0409";
  const blockchain_address =
    "ttowKp8Amrt2FQ2eNdsbMsW2EEeEsEmsT8KHLvPhVppp9zs8k";

  it("encodes a named subaccount address", () => {
    const encoded_address = encodeNamedSubaccountAddress({
      workspaceId: workspace_id,
      accountName: name,
      ss58Format: ss58_format,
    });
    expect(encoded_address).toEqual(blockchain_address);
  });

  it("recovers the Workspace ID and account name from a named subaccount address", () => {
    const decoded_ids = decodeNamedSubaccountAddress(
      blockchain_address,
      ss58_format,
    );
    expect(decoded_ids).toEqual({
      workspaceId: workspace_id,
      accountName: name,
    });
  });

  it("classifies the named subaccount from its address", () => {
    const decoded_info = decodeAddress(blockchain_address, ss58_format);
    const expected_info: BlockchainAccountInfo = {
      address: blockchain_address,
      accountId: account_id,
      accountType: AccountType.NamedSubaccount,
      workspaceId: workspace_id,
      accountName: name,
    };
    expect(decoded_info).toEqual(expected_info);
  });
});

describe("Address with invalid named subaccount name bytes", () => {
  const ss58_format = 5335;

  // Builds the raw account id for a named subaccount layout by hand: anyone can construct an account
  // id that carries a valid checksum over arbitrary name bytes - no private key is needed.
  function buildNamedSubaccountAddress(nameBytes: Uint8Array): string {
    const workspaceIdBytes = Buffer.alloc(4);
    workspaceIdBytes.writeUInt32LE(1, 0);
    const openPart = Buffer.concat([
      workspaceIdBytes,
      Buffer.from([AccountType.NamedSubaccount]),
      Buffer.from(nameBytes),
    ]);
    const checksum = blake2b(openPart, { dkLen: 32 });
    const accountId = Buffer.concat([
      openPart,
      Buffer.from(checksum.slice(openPart.length)),
    ]);
    return ss58Encode(accountId, ss58_format);
  }

  const invalidNames: [string, Uint8Array][] = [
    ["control character", Uint8Array.from([0x00, ...Buffer.from("nvalid123")])],
    ["invalid UTF-8", Uint8Array.from([0xff, ...Buffer.from("nvalid123")])],
    ["printable ASCII outside the allowed set", Buffer.from("invalid@12")],
  ];

  it.each(invalidNames)(
    "decodes address with %s in name bytes as Regular",
    (_description, nameBytes) => {
      const address = buildNamedSubaccountAddress(nameBytes);
      const decoded_info = decodeAddress(address, ss58_format);
      expect(decoded_info.accountType).toEqual(AccountType.Regular);
      expect("workspaceId" in decoded_info).toBe(false);
      expect("accountName" in decoded_info).toBe(false);
    },
  );

  it.each(invalidNames)(
    "throws when address with %s in name bytes is decoded as NamedSubaccount",
    (_description, nameBytes) => {
      const address = buildNamedSubaccountAddress(nameBytes);
      expect(() => decodeNamedSubaccountAddress(address, ss58_format)).toThrow(
        new Error(
          "Provided address is not a NamedSubaccount address but is a Regular address",
        ),
      );
      expect(() => decodeNamedSubaccountAddress(address, ss58_format)).toThrow(
        AccountTypeMismatchError,
      );
    },
  );

  it("decodes an address with valid name bytes built the same way as NamedSubaccount", () => {
    const address = buildNamedSubaccountAddress(Buffer.from("example123"));
    const decoded_info = decodeAddress(address, ss58_format);
    expect(decoded_info.accountType).toEqual(AccountType.NamedSubaccount);
    if (decoded_info.accountType !== AccountType.NamedSubaccount) {
      throw new Error("Expected a named subaccount-info variant");
    }
    expect(decoded_info.workspaceId).toEqual(1);
    expect(decoded_info.accountName).toEqual("example123");
  });
});

describe("Account type mismatch", () => {
  const ss58_format = 5335;

  // Alice
  const account_id =
    "0xd43593c715fdd31c61141abd04a99fd6822c8558854ccde39a5684e7a56da27d";
  const regular_address = "ttqxHzRJmmjFBcE7Lb5Xs4GNMq2gFSt28JyvTEqjhqzE9EGP4";

  it("Classifies the regular address as Regular with Alice's account id", () => {
    const info = decodeAddress(regular_address, ss58_format);
    expect(info.accountType).toEqual(AccountType.Regular);
    expect(info.accountId).toEqual(account_id);
  });

  it("Checks that regular address can not be decoded as a Workspace primary account", () => {
    expect(() =>
      decodeWorkspacePrimaryAddress(regular_address, ss58_format),
    ).toThrow(
      new Error(
        "Provided address is not a Primary address but is a Regular address",
      ),
    );
    expect(() =>
      decodeWorkspacePrimaryAddress(regular_address, ss58_format),
    ).toThrow(AccountTypeMismatchError);
  });

  it("Checks that regular address can not be decoded as a numbered subaccount", () => {
    expect(() =>
      decodeNumberedSubaccountAddress(regular_address, ss58_format),
    ).toThrow(
      new Error(
        "Provided address is not a NumberedSubaccount address but is a Regular address",
      ),
    );
    expect(() =>
      decodeNumberedSubaccountAddress(regular_address, ss58_format),
    ).toThrow(AccountTypeMismatchError);
  });

  it("Checks that regular address can not be decoded as a named subaccount", () => {
    expect(() =>
      decodeNamedSubaccountAddress(regular_address, ss58_format),
    ).toThrow(
      new Error(
        "Provided address is not a NamedSubaccount address but is a Regular address",
      ),
    );
    expect(() =>
      decodeNamedSubaccountAddress(regular_address, ss58_format),
    ).toThrow(AccountTypeMismatchError);
  });
});
