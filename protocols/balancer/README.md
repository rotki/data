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

The generator lives in `tools/balancer_snapshot` in the rotki application repository.
Pass the block from an existing snapshot to reproduce it. The generator produces the
matching address index at the same time. Beets on Sonic has a separate live discovery path.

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
