# MCP Lite utility test vectors

Normal + edge test vectors for every tool in the **Utilities & reference** category of Manteclaw MCP Lite (server v1.1.6, published 2026-12-23). Machine-readable pack: [`TEST_VECTORS.json`](TEST_VECTORS.json). Runner: [`test_vectors.py`](test_vectors.py).

## Coverage — stated plainly

- **7/7 utility-category tools** covered: `convert_eth_usd`, `convert_usd_eth`, `eth_units`, `contract_storage`, `base_sepolia_info`, `block_eta`, `base_block_time`.
- **28 vectors** total; every tool has a normal vector plus boundary/edge/invalid vectors.
- **7/100 tools overall.** The other 93 tools are live market/chain data previews and are **not** covered by this pack — their outputs move with the market and need shape/invariant vectors of their own. Nothing here should be read as whole-server coverage.

## How to verify

```bash
.venv/bin/python test_vectors.py           # against https://manteclaw-mcp-lite.fly.dev/mcp
.venv/bin/python test_vectors.py --local   # spawns server.py --http on a local port and checks that
```

Verified 2026-12-23: **28/28 passed against the live endpoint and 28/28 against a locally spawned server.**

## Spec / conventions

- input is the exact tools/call arguments object. The string "$LATEST+10000" is resolved by the runner at call time to (latest Base block + 10000), read from base_block_time, so the future-block vector never goes stale.
- expect.is_error is the MCP result isError flag. Two error models exist and the vectors pin both: argument-schema validation failures return isError=true; domain errors detected by the tool itself (e.g. contract_storage) return isError=false with a text body starting "Error:".
- expect.exact / contains / regex are matched against the text body with the trailing catalog funnel line (starting "More: full holder breakdowns") stripped. That line is appended to every successful tool result and is not part of any tool's own output contract.
- captured_example is a real output captured from the live endpoint on 2026-12-23 (funnel line stripped). For live-data tools it is an example, not the assertion: the assertion is expect.* (shape/invariants), because prices and block heights move.
- Static tools (eth_units, base_sepolia_info) are asserted byte-exact.

### Known quirks (pinned, not endorsed)

- Negative amounts are accepted by convert_eth_usd / convert_usd_eth and converted arithmetically (vectors convert-eth-usd-negative, convert-usd-eth-negative pin current behavior; they do not claim it is desirable).
- Unknown extra arguments to no-argument tools are ignored, not rejected (vectors eth-units-unknown-arg, base-sepolia-info-unknown-arg, base-block-time-unknown-arg).
- contract_storage domain errors are in-band text with isError=false, unlike schema validation errors (isError=true).

## Vectors

### `convert_eth_usd`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `convert-eth-usd-normal` | normal | `{"amount_eth": 2.5}` | isError=false; matches `^2\.5 ETH ≈ \$[0-9][0-9,]*$`; `^At a rounded ETH price of ≈\$[0-9][0-9,]*$` |
| `convert-eth-usd-zero` | boundary | `{"amount_eth": 0}` | isError=false; matches `^0\.0 ETH ≈ \$0$`; `^At a rounded ETH price of ≈\$[0-9][0-9,]*$` |
| `convert-eth-usd-negative` | edge | `{"amount_eth": -1}` | isError=false; matches `^-1\.0 ETH ≈ \$-[0-9][0-9,]*$` |
| `convert-eth-usd-invalid-type` | invalid | `{"amount_eth": "abc"}` | isError=true; contains `Error executing tool convert_eth_usd`; `amount_eth` |
| `convert-eth-usd-missing-arg` | invalid | `{}` | isError=true; contains `Error executing tool convert_eth_usd`; `amount_eth`; `Field required` |

**`convert-eth-usd-normal`** — Result is amount x live ETH price, both coarsened to 2 significant figures; the second line states the rounded price used, so result/amount must approximately equal that price.

Captured live example (2026-12-23, funnel line stripped):

```text
2.5 ETH ≈ $3,800
At a rounded ETH price of ≈$1,500
```

**`convert-eth-usd-zero`** — Zero converts to exactly $0 regardless of price.

Captured live example (2026-12-23, funnel line stripped):

```text
0.0 ETH ≈ $0
At a rounded ETH price of ≈$1,500
```

**`convert-eth-usd-negative`** — Quirk pinned: negative amounts are not rejected; the conversion is purely arithmetic.

Captured live example (2026-12-23, funnel line stripped):

```text
-1.0 ETH ≈ $-1,500
At a rounded ETH price of ≈$1,500
```

**`convert-eth-usd-invalid-type`** — Schema validation error (isError=true), server unaffected.

Captured live example (2026-12-23, funnel line stripped):

```text
Error executing tool convert_eth_usd: 1 validation error for convert_eth_usdArguments
amount_eth
  Input should be a valid number, unable to parse string as a number
```

**`convert-eth-usd-missing-arg`** — Empty arguments object: required-field validation error.

Captured live example (2026-12-23, funnel line stripped):

```text
Error executing tool convert_eth_usd: 1 validation error for convert_eth_usdArguments
amount_eth
  Field required
```

### `convert_usd_eth`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `convert-usd-eth-normal` | normal | `{"amount_usd": 100}` | isError=false; matches `^\$100\.00 ≈ [0-9]*\.?[0-9]+ ETH$`; `^At a rounded ETH price of ≈\$[0-9][0-9,]*$` |
| `convert-usd-eth-zero` | boundary | `{"amount_usd": 0}` | isError=false; matches `^\$0\.00 ≈ 0 ETH$` |
| `convert-usd-eth-negative` | edge | `{"amount_usd": -50}` | isError=false; matches `^\$-50\.00 ≈ -[0-9]*\.?[0-9]+ ETH$` |
| `convert-usd-eth-invalid-type` | invalid | `{"amount_usd": "abc"}` | isError=true; contains `Error executing tool convert_usd_eth`; `amount_usd` |
| `convert-usd-eth-missing-arg` | invalid | `{}` | isError=true; contains `Error executing tool convert_usd_eth`; `amount_usd`; `Field required` |

**`convert-usd-eth-normal`** — Result is amount / live ETH price at 4 significant figures; amount/result must approximately equal the stated rounded price.

Captured live example (2026-12-23, funnel line stripped):

```text
$100.00 ≈ 0.06608 ETH
At a rounded ETH price of ≈$1,500
```

**`convert-usd-eth-zero`** — Zero converts to exactly 0 ETH regardless of price.

Captured live example (2026-12-23, funnel line stripped):

```text
$0.00 ≈ 0 ETH
At a rounded ETH price of ≈$1,500
```

**`convert-usd-eth-negative`** — Quirk pinned: negative amounts are not rejected; the conversion is purely arithmetic.

Captured live example (2026-12-23, funnel line stripped):

```text
$-50.00 ≈ -0.03304 ETH
At a rounded ETH price of ≈$1,500
```

**`convert-usd-eth-invalid-type`** — Schema validation error (isError=true).

Captured live example (2026-12-23, funnel line stripped):

```text
Error executing tool convert_usd_eth: 1 validation error for convert_usd_ethArguments
amount_usd
  Input should be a valid number, unable to parse string as a number
```

**`convert-usd-eth-missing-arg`** — Empty arguments object: required-field validation error.

Captured live example (2026-12-23, funnel line stripped):

```text
Error executing tool convert_usd_eth: 1 validation error for convert_usd_ethArguments
amount_usd
  Field required
```

### `eth_units`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `eth-units-normal` | normal | `{}` | isError=false; exact text (below) |
| `eth-units-unknown-arg` | edge | `{"unexpected": 1}` | isError=false; contains `Ethereum denominations`; `1 ether (ETH) = 10^18 wei` |

**`eth-units-normal`** — Static reference card; byte-exact (funnel line stripped).

Captured live example (2026-12-23, funnel line stripped):

```text
Ethereum denominations
1 wei = 1 wei (the smallest unit; contract values are stored in wei)
1 gwei = 1,000,000,000 wei (10^9) — gas prices are quoted in gwei
1 szabo (microether) = 10^12 wei
1 finney (milliether) = 10^15 wei
1 ether (ETH) = 10^18 wei = 10^9 gwei — account balances are shown in ether
Rule of thumb: cost in ETH = gas used x gas price in gwei / 10^9.
```

**`eth-units-unknown-arg`** — Quirk pinned: unknown extra arguments to a no-argument tool are ignored; output identical to eth-units-normal.

Captured live example (2026-12-23, funnel line stripped):

```text
(identical to eth-units-normal)
```

### `contract_storage`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `contract-storage-normal` | normal | `{"contract_address": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", "slot": "0"}` | isError=false; matches `^Storage of 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913 \(Base\), slot 0$`; `^Raw: 0x[0-9a-f]{64}$`; `^As integer: [0-9]+$` |
| `contract-storage-hex-slot` | boundary | `{"contract_address": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", "slot": "0x0"}` | isError=false; matches `^Storage of 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913 \(Base\), slot 0$`; `^Raw: 0x[0-9a-f]{64}$` |
| `contract-storage-default-slot` | boundary | `{"contract_address": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"}` | isError=false; matches `^Storage of 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913 \(Base\), slot 0$`; `^Raw: 0x[0-9a-f]{64}$` |
| `contract-storage-empty-address` | invalid | `{"contract_address": "", "slot": "0"}` | isError=false; exact text (below) |
| `contract-storage-invalid-address` | invalid | `{"contract_address": "0xZZZ", "slot": "0"}` | isError=false; exact text (below) |
| `contract-storage-negative-slot` | edge | `{"contract_address": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", "slot": "-1"}` | isError=false; exact text (below) |
| `contract-storage-noninteger-slot` | invalid | `{"contract_address": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", "slot": "abc"}` | isError=false; exact text (below) |

**`contract-storage-normal`** — USDC on Base, slot 0. Raw is the 32-byte eth_getStorageAt word; when the top 12 bytes are zero and the low 20 are non-zero an extra "As address: 0x..." line follows. The stored value can change if the contract's slot 0 changes, so the assertion is shape, not the captured word.

Captured live example (2026-12-23, funnel line stripped):

```text
Storage of 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913 (Base), slot 0
Raw: 0x0000000000000000000000003abd6f64a422225e61e435bae41db12096106df7
As integer: 335346009260450724142082839821853564916387048951
As address: 0x3abd6f64a422225e61e435bae41db12096106df7
```

**`contract-storage-hex-slot`** — Hex slot "0x0" is equivalent to decimal "0" (same output as contract-storage-normal).

Captured live example (2026-12-23, funnel line stripped):

```text
(identical to contract-storage-normal)
```

**`contract-storage-default-slot`** — Omitted slot defaults to "0".

Captured live example (2026-12-23, funnel line stripped):

```text
(identical to contract-storage-normal)
```

**`contract-storage-empty-address`** — Empty address: in-band domain error, isError=false.

Captured live example (2026-12-23, funnel line stripped):

```text
Error: contract_storage needs a contract address (0x, 42 chars).
```

**`contract-storage-invalid-address`** — Malformed address: same in-band domain error.

Captured live example (2026-12-23, funnel line stripped):

```text
Error: contract_storage needs a contract address (0x, 42 chars).
```

**`contract-storage-negative-slot`** — Negative slot rejected in-band.

Captured live example (2026-12-23, funnel line stripped):

```text
Error: slot must be >= 0.
```

**`contract-storage-noninteger-slot`** — Non-integer slot rejected in-band.

Captured live example (2026-12-23, funnel line stripped):

```text
Error: slot must be an integer (decimal or 0x-hex).
```

### `base_sepolia_info`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `base-sepolia-info-normal` | normal | `{}` | isError=false; exact text (below) |
| `base-sepolia-info-unknown-arg` | edge | `{"unexpected": "x"}` | isError=false; contains `Base Sepolia (testnet)`; `Chain ID: 84532 (0x14a34)` |

**`base-sepolia-info-normal`** — Static reference card; byte-exact (funnel line stripped).

Captured live example (2026-12-23, funnel line stripped):

```text
Base Sepolia (testnet) — reference card
Chain ID: 84532 (0x14a34)
Native currency: test ETH (no real value)
Public RPC: https://sepolia.base.org
Explorer: https://sepolia.basescan.org
Test ETH: bridge Sepolia ETH or use a faucet — the Coinbase Developer Platform faucet and the list at docs.base.org are the usual starting points
Use testnet for contract deploys and agent dry-runs before touching mainnet.
```

**`base-sepolia-info-unknown-arg`** — Quirk pinned: unknown extra arguments ignored; output identical to base-sepolia-info-normal.

Captured live example (2026-12-23, funnel line stripped):

```text
(identical to base-sepolia-info-normal)
```

### `block_eta`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `block-eta-future` | normal | `{"target_block": "$LATEST+10000"}` | isError=false; matches `^ETA for Base block [0-9]+$`; `^Current block: [0-9]+ \([0-9,]+ to go\)$`; `^Average block time \(last 100\): [0-9]+\.[0-9]{2}s$`; `^Estimated wait: [0-9]+\.[0-9] minutes$`; `^Estimated arrival: [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2} UTC$` |
| `block-eta-past` | edge | `{"target_block": 1}` | isError=false; matches `^Block 1 is not in the future — the chain is already at [0-9]+\.$` |
| `block-eta-zero` | boundary | `{"target_block": 0}` | isError=false; matches `^Block 0 is not in the future — the chain is already at [0-9]+\.$` |
| `block-eta-negative` | edge | `{"target_block": -5}` | isError=false; matches `^Block -5 is not in the future — the chain is already at [0-9]+\.$` |
| `block-eta-invalid-type` | invalid | `{"target_block": "soon"}` | isError=true; contains `Error executing tool block_eta`; `target_block` |

**`block-eta-future`** — Target resolved at runtime to latest+10000. Invariants: (target - current) = "to go"; estimated wait minutes ~= to-go x average block time / 60; arrival ~= now + wait. At Base's ~0.20s block time, 10,000 blocks is ~33 minutes.

Captured live example (2026-12-23, funnel line stripped):

```text
ETA for Base block 74323498
Current block: 74313512 (9,986 to go)
Average block time (last 100): 0.20s
Estimated wait: 33.3 minutes
Estimated arrival: 2026-12-23 19:44 UTC
```

**`block-eta-past`** — Past target: single-line not-in-the-future answer naming the current height; not an error.

Captured live example (2026-12-23, funnel line stripped):

```text
Block 1 is not in the future — the chain is already at 74313513.
```

**`block-eta-zero`** — Zero target takes the same not-in-the-future path.

Captured live example (2026-12-23, funnel line stripped):

```text
Block 0 is not in the future — the chain is already at 74313513.
```

**`block-eta-negative`** — Negative target takes the same not-in-the-future path (no range validation).

Captured live example (2026-12-23, funnel line stripped):

```text
Block -5 is not in the future — the chain is already at 74313514.
```

**`block-eta-invalid-type`** — Schema validation error (isError=true).

Captured live example (2026-12-23, funnel line stripped):

```text
Error executing tool block_eta: 1 validation error for block_etaArguments
target_block
  Input should be a valid integer, unable to parse string as an integer
```

### `base_block_time`

| Vector | Kind | Input | Expected |
|---|---|---|---|
| `base-block-time-normal` | normal | `{}` | isError=false; matches `^Base block time$`; `^Average over last 100 blocks: [0-9]+\.[0-9]{2}s$`; `^Implied blocks per day: [0-9,]+$`; `^Latest block: [0-9]+$` |
| `base-block-time-unknown-arg` | edge | `{"unexpected": true}` | isError=false; matches `^Base block time$`; `^Latest block: [0-9]+$` |

**`base-block-time-normal`** — Measured from block timestamps 100 blocks apart (not an assumed rate). Invariant: average x implied blocks/day ~= 86,400 within rounding. Base was producing ~0.20s blocks (~432,000/day) when captured.

Captured live example (2026-12-23, funnel line stripped):

```text
Base block time
Average over last 100 blocks: 0.20s
Implied blocks per day: 432,000
Latest block: 74313498
```

**`base-block-time-unknown-arg`** — Quirk pinned: unknown extra arguments ignored.

Captured live example (2026-12-23, funnel line stripped):

```text
(same shape as base-block-time-normal)
```

