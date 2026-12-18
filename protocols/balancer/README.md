# Balancer pool snapshots

The files under `v1/` are frozen Balancer and CoW AMM metadata for rotki. Each file
is named `<chain-id>-<protocol-version>.json` and records its source block. The version
of the directory describes the snapshot format. The version in the filename
describes the Balancer protocol.

The app downloads the file for a chain and version when its bundled address index
recognizes a pool or gauge, or when the user requests a cache refresh. Each pool
entry includes the ERC20 metadata of the pool token, its underlying token addresses,
and the gauges that hold it. Publish the data on `develop` before using its index on
the app's `develop` branch, and on `main` before releasing an app with the index.

Beets on Sonic has a separate live discovery path. The offline generator in this directory
produces the JSON snapshot and matching binary address index together.

The supplemental addresses in the generator's source manifest come from a
cross-check of rotki's existing Balancer caches. Pool metadata and each gauge's
LP token were checked on-chain at the recorded snapshot block.

Base and Monad use the official Balancer exit app's network inventories as the
baseline. These files record the baseline block separately from the snapshot
block.

- [Base inventory at block 51,987,120](https://legacy.balancer.fi/assets/base-CoDG9B8o.js)
- [Monad inventory at block 109,302,111](https://legacy.balancer.fi/assets/monad-dHbitpNU.js)

Base includes registrations through block 71,673,523. Monad is pinned at the
published baseline. A cross-check against the on-chain factories from the
Balancer SDK found their pools in the baseline. Later direct vault registrations
remain outside the verified Monad coverage.


## Generate snapshots

Use a historical RPC that serves the relevant logs and the pinned block state.
The [source manifest](sources.json) uses vault and gauge factory deployments from the
[Balancer exit app](https://legacy.balancer.fi/), Balancer's
[V1 deployment addresses](https://balancer.gitbook.io/balancer-v2/v1/smart-contracts/addresses),
and the CoW AMM factories.

From the data repository root, set `BALANCER_SNAPSHOT_RPC` to an RPC for the chain and run

```sh
uv run --script protocols/balancer/generate.py \
  --chain 1 --block <pinned-block> \
  --snapshot-dir protocols/balancer/v1 \
  --index-dir <rotki-app-checkout>/rotkehlchen/data
```

The script declares its Python dependencies for `uv` and runs independently of the app.
Set `BALANCER_SNAPSHOT_LOG_RPC` when a separate RPC serves historical logs. Use
`--max-blocks` if that RPC limits each request to a fixed block span. An
Etherscan-compatible `--explorer` can also supply logs. For Etherscan V2, use the
`ETHERSCAN_API_KEY` environment variable.

Each binary index contains one 20-byte value per pool or gauge. For reproduction,
use the block recorded in the existing snapshot file. Rebuild the snapshot and index
together so that first-use discovery and the imported data agree.

Use `--baseline` with a v2/v3 inventory exported from the Balancer exit app to
start the log scan after the inventory's recorded block. The input JSON keeps
the exit app's `meta`, `v2Pools`, `v3Pools`, and `gauges` fields. The generator
verifies the pool and gauge metadata via RPC at `--block`.
