import {
  encodeWorkspacePrimaryAddress,
  encodeNumberedSubaccountAddress,
  encodeNamedSubaccountAddress,
  AccountType,
  DecodedAddressWithFormat,
  Ss58Error,
  Ss58FormatMismatchError,
  decodeWorkspacePrimaryAddress,
  decodeNumberedSubaccountAddress,
  decodeNamedSubaccountAddress,
  decodeAddress,
  decodeAddressWithFormat,
  SS58_FORMAT_TREVO_ASSET_HUB,
  accountName,
  workspaceId,
  numberedSubaccountId,
} from "../src/keyless";

describe("Primary", () => {
  const workspace_id = workspaceId(123);
  const account_id =
    "0x7b00000001293833058fc7db52fc03f6ce344bca98bd7825ff747743f1ff63e2";
  const blockchain_address =
    "ttowKp8AmQuGfbBGikG2pbdYNnErhHRaLrdktJeZEfJVeVnTp";
  const blockchain_address_ss58_42 =
    "5EqykH6EjAZ513RNK37NMagT2KPL4xr2vJXxGCRucbXqBSA7";

  it("defaults to Trevo Asset Hub format when encoding the address of the Workspace primary account", () => {
    const encoded_address = encodeWorkspacePrimaryAddress({
      workspaceId: workspace_id,
    });
    expect(encoded_address).toEqual(blockchain_address);
  });

  it("uses the requested SS58 format for the address of the Workspace primary account", () => {
    const encoded_address = encodeWorkspacePrimaryAddress({
      workspaceId: workspace_id,
      ss58Format: 42,
    });
    expect(encoded_address).toEqual(blockchain_address_ss58_42);
  });

  it("defaults to Trevo Asset Hub format when decoding the address of the Workspace primary account", () => {
    const decoded_workspace_id =
      decodeWorkspacePrimaryAddress(blockchain_address);
    expect(decoded_workspace_id).toEqual(workspace_id);
  });

  it("checks the expected SS58 format before recovering the Workspace ID", () => {
    expect(() => decodeWorkspacePrimaryAddress(blockchain_address, 42)).toThrow(
      new Error("Expected SS58 format 42 but found 5335"),
    );
    expect(() => decodeWorkspacePrimaryAddress(blockchain_address, 42)).toThrow(
      Ss58Error,
    );
  });

  it("classifies the Workspace primary account using the default SS58 format", () => {
    const decoded_address_info = decodeAddress(blockchain_address);
    const expected_address_info = {
      address: blockchain_address,
      accountId: account_id,
      accountType: AccountType.Primary,
      workspaceId: workspace_id,
    };
    expect(decoded_address_info).toEqual(expected_address_info);
  });

  it("checks the expected SS58 format before classifying the Workspace primary account", () => {
    expect(() => decodeAddress(blockchain_address, 42)).toThrow(
      new Error("Expected SS58 format 42 but found 5335"),
    );
    expect(() => decodeAddress(blockchain_address, 42)).toThrow(Ss58Error);
  });
});

describe("NumberedSubaccount", () => {
  const workspace_id = workspaceId(123);
  const numbered_subaccount_id = numberedSubaccountId(456);
  const account_id =
    "0x7b00000002c801000033399aeb61b087f1a20a58c41ea5ff1b7bfb2fda27bfc0";
  const blockchain_address =
    "ttowKp8AmjjQh4GoN7xMiQWwVyyrU1Pu7GRf5HxFmV5t43TXG";
  const blockchain_address_ss58_42 =
    "5EqykH6F3zh6U8x1gjSGAU5aE4P6nwAoL6S9FW8SSNvEj5KD";

  it("defaults to Trevo Asset Hub format when encoding a numbered subaccount address", () => {
    const encoded_address = encodeNumberedSubaccountAddress({
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
    });
    expect(encoded_address).toEqual(blockchain_address);
  });

  it("uses the requested SS58 format for the numbered subaccount address", () => {
    const encoded_address = encodeNumberedSubaccountAddress({
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
      ss58Format: 42,
    });
    expect(encoded_address).toEqual(blockchain_address_ss58_42);
  });

  it("defaults to Trevo Asset Hub format when decoding a numbered subaccount address", () => {
    const decoded_ids = decodeNumberedSubaccountAddress(blockchain_address);
    expect(decoded_ids).toEqual({
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
    });
  });

  it("checks the expected SS58 format before recovering both numbered subaccount identifiers", () => {
    expect(() =>
      decodeNumberedSubaccountAddress(blockchain_address, 42),
    ).toThrow(new Error("Expected SS58 format 42 but found 5335"));
    expect(() =>
      decodeNumberedSubaccountAddress(blockchain_address, 42),
    ).toThrow(Ss58Error);
  });

  it("classifies the numbered subaccount using the default SS58 format", () => {
    const decoded_address_info = decodeAddress(blockchain_address);
    const expected_address_info = {
      address: blockchain_address,
      accountId: account_id,
      accountType: AccountType.NumberedSubaccount,
      workspaceId: workspace_id,
      numberedSubaccountId: numbered_subaccount_id,
    };
    expect(decoded_address_info).toEqual(expected_address_info);
  });

  it("checks the expected SS58 format before classifying the numbered subaccount", () => {
    expect(() => decodeAddress(blockchain_address, 42)).toThrow(
      new Error("Expected SS58 format 42 but found 5335"),
    );
    expect(() => decodeAddress(blockchain_address, 42)).toThrow(Ss58Error);
  });
});

describe("NamedSubaccount", () => {
  const workspace_id = workspaceId(123);
  const name = accountName("example123");
  const account_id =
    "0x7b000000036578616d706c653132330a72315aba532de9903c05a71e7d2d0409";
  const blockchain_address =
    "ttowKp8Amrt2FQ2eNdsbMsW2EEeEsEmsT8KHLvPhVppp9zs8k";
  const blockchain_address_ss58_42 =
    "5EqykH6FB9Jeoto2CefudTAJUimW2K99Bz4QswaAn7rLge2y";

  it("defaults to Trevo Asset Hub format when encoding a named subaccount address", () => {
    const encoded_address = encodeNamedSubaccountAddress({
      workspaceId: workspace_id,
      accountName: name,
    });
    expect(encoded_address).toEqual(blockchain_address);
  });

  it("uses the requested SS58 format for the named subaccount address", () => {
    const encoded_address = encodeNamedSubaccountAddress({
      workspaceId: workspace_id,
      accountName: name,
      ss58Format: 42,
    });
    expect(encoded_address).toEqual(blockchain_address_ss58_42);
  });

  it("defaults to Trevo Asset Hub format when decoding a named subaccount address", () => {
    const decoded_ids = decodeNamedSubaccountAddress(blockchain_address);
    expect(decoded_ids).toEqual({
      workspaceId: workspace_id,
      accountName: name,
    });
  });

  it("checks the expected SS58 format before recovering the Workspace ID and account name", () => {
    expect(() => decodeNamedSubaccountAddress(blockchain_address, 42)).toThrow(
      new Error("Expected SS58 format 42 but found 5335"),
    );
    expect(() => decodeNamedSubaccountAddress(blockchain_address, 42)).toThrow(
      Ss58Error,
    );
  });

  it("classifies the named subaccount using the default SS58 format", () => {
    const decoded_address_info = decodeAddress(blockchain_address);
    const expected_address_info = {
      address: blockchain_address,
      accountId: account_id,
      accountType: AccountType.NamedSubaccount,
      workspaceId: workspace_id,
      accountName: name,
    };
    expect(decoded_address_info).toEqual(expected_address_info);
  });

  it("checks the expected SS58 format before classifying the named subaccount", () => {
    expect(() => decodeAddress(blockchain_address, 42)).toThrow(
      new Error("Expected SS58 format 42 but found 5335"),
    );
    expect(() => decodeAddress(blockchain_address, 42)).toThrow(Ss58Error);
  });
});

describe("decodeAddressWithFormat", () => {
  // decodeAddressWithFormat decodes an address of any (non-reserved) format,
  // returning the classification and the format found in the address - the
  // counterpart of the Rust from_ss58check_with_version for addresses whose format
  // is not known up front.
  const workspace_id = 123;
  const account_id =
    "0x7b00000001293833058fc7db52fc03f6ce344bca98bd7825ff747743f1ff63e2";
  const blockchain_address =
    "ttowKp8AmQuGfbBGikG2pbdYNnErhHRaLrdktJeZEfJVeVnTp";
  const blockchain_address_ss58_42 =
    "5EqykH6EjAZ513RNK37NMagT2KPL4xr2vJXxGCRucbXqBSA7";

  it("Decodes a Trevo Asset Hub address to the same info as decodeAddress, plus the format.", () => {
    const result: DecodedAddressWithFormat =
      decodeAddressWithFormat(blockchain_address);
    expect(result.ss58Format).toEqual(SS58_FORMAT_TREVO_ASSET_HUB);
    expect(result.info).toEqual(decodeAddress(blockchain_address));
  });

  it("Decodes an address of a foreign format without an expected format.", () => {
    // decodeAddress would throw UnexpectedFormat here.
    const result = decodeAddressWithFormat(blockchain_address_ss58_42);
    expect(result.ss58Format).toEqual(42);
    expect(result.info.accountId).toEqual(account_id);
    expect(result.info.accountType).toEqual(AccountType.Primary);
    if (result.info.accountType !== AccountType.Primary) {
      throw new Error("Expected a Workspace primary account-info variant");
    }
    expect(result.info.workspaceId).toEqual(workspace_id);
    // The address field is the input spelling verbatim.
    expect(result.info.address).toEqual(blockchain_address_ss58_42);
  });

  it("Rejects an invalid address with its validation kind, never UnexpectedFormat.", () => {
    let error: unknown;
    try {
      decodeAddressWithFormat(blockchain_address.slice(0, -1));
    } catch (e) {
      error = e;
    }
    if (!(error instanceof Ss58Error)) {
      throw new Error(`expected Ss58Error, got ${String(error)}`);
    }
    expect(error.kind).not.toEqual("UnexpectedFormat");
  });

  it("Rejects raw account id hex outright (it carries no SS58 format to report).", () => {
    expect(() => decodeAddressWithFormat(account_id)).toThrow(
      new Error(
        "Raw account id hex is not an SS58 address; use decodeAccountId",
      ),
    );
  });
});

describe("Ss58Error constructor taxonomy guard", () => {
  it("accepts each of the four directly constructible kinds", () => {
    for (const kind of [
      "InvalidBase58",
      "InvalidLength",
      "InvalidChecksum",
      "InvalidFormat",
    ] as const) {
      const error = new Ss58Error(kind, "message");
      expect(error.kind).toBe(kind);
    }
  });

  it("rejects a bare UnexpectedFormat: that kind is the subclass's", () => {
    // A bare Ss58Error with the "UnexpectedFormat" kind would carry no expected/found
    // pair and fail the `instanceof Ss58FormatMismatchError` the documentation
    // promises for that kind; the Python constructor rejects the same misuse.
    expect(() => new Ss58Error("UnexpectedFormat", "message")).toThrow(
      RangeError,
    );
    expect(() => new Ss58Error("UnexpectedFormat", "message")).toThrow(
      /Ss58FormatMismatchError/,
    );
  });

  it("rejects a kind outside the shared taxonomy", () => {
    expect(() => new Ss58Error("Bogus" as never, "message")).toThrow(
      RangeError,
    );
    expect(() => new Ss58Error("Bogus" as never, "message")).toThrow(
      /Unknown Ss58Error kind/,
    );
  });

  it("still constructs the UnexpectedFormat subclass (its super() kind is accepted)", () => {
    const error = new Ss58FormatMismatchError(5335, 42);
    expect(error.kind).toBe("UnexpectedFormat");
    expect(error).toBeInstanceOf(Ss58Error);
    expect([error.expected, error.found]).toEqual([5335, 42]);
  });
});
