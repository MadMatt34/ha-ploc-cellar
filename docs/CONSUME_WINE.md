# Wine consumption action

[Version française](CONSUME_WINE.fr.md)

## Status

This document records the protocol analysis and implementation constraints for a future Home Assistant action that consumes one bottle of wine. It does **not** claim that a write operation is implemented or enabled.

The current integration remains read-only. Its synchronization request sends `Objects={}`. A consumption action is a deliberate extension of that boundary and must not be enabled until the write path, local commit and recovery behavior are validated together.

## Confirmed PLOUD data model

The public PLOUD server source defines an `Order` with these relevant compact fields:

| Field | Meaning |
|---|---|
| `id` | Object identifier |
| `sid` | Device identifier |
| `nm` | Name |
| `tc` / `tm` | Creation / last-modification timestamps |
| `tp` | Synchronization timestamp in milliseconds |
| `wi` | Wine reference |
| `in` | Purchased quantity |
| `ot` | Consumed quantity |
| `dt` | Movement date |
| `cm` | Comments |
| `ve` | Vendor reference |
| `up` | Unit price |
| `cy` | Currency |
| `oc` | Occasion |
| `ap` | Application/choppe reference |
| `sk` | Application SKU |
| `wn` | Application wine number |
| `pu` | Product URL |

The PLOUD server accepts object collections in the `POST /sync/exec` synchronization request. Its `SyncObjects.AllObjects()` assigns the server-side cellar reference, last-modification time and synchronization timestamp before saving the objects. It does not assign the device identifier in that method; the submitted `sid` therefore remains significant.

The server's response query excludes records whose `sid` equals the request's `Device` identifier. A normal follow-up sync using the same `Device` therefore cannot return the client's own submitted objects, even with a full snapshot (`LastSyncTime=1`).

There is a promising alternative to manually applying the submitted objects locally: perform a read-only follow-up sync with a different, stable reader `Device` identifier. The server uses the request's `Device` as `CallerId` for this filter, so objects written with the integration's regular `sid` would no longer be excluded. This strategy is **not yet validated**: `Device` is also passed to the external authentication and signature services, and their acceptance of a secondary identifier must be tested before relying on this readback path.

## Confirmed Android behavior

The Android bridge command `consumeWine` resolves a RackItem and invokes its native `consume()` method. The native method clears the RackItem's Wine reference and saves the RackItem. The analyzed call path does not invoke `Order.make()`, does not call `Wine.updateStock()`, and does not directly decrement the Wine bottle count.

A separate `Order.make(RackItem)` helper exists in the APK, but its presence is not evidence that the `consumeWine` command calls it. The native bridge command therefore represents clearing a physical position, not a proven accounting movement.

The proposed Home Assistant action is intentionally a different, explicit business operation: record one consumed bottle as an Order and, when a physical RackItem is selected, clear that position in the same PLOUD write request.

## Proposed operation

A single consumption must be represented by one atomic PLOUD synchronization request containing:

1. One new `Order` linked to the selected Wine, with `in=0` and `ot=1`.
2. Optionally, one existing `RackItem` update with its `wi` reference cleared, if the user selected a physical position.

The action must never modify `Wine.bo` directly. The integration reconstructs effective stock from Orders and physical RackItems; writing both an Order and a raw bottle-count decrement would risk double-counting.

A RackItem must not be selected implicitly when multiple physical positions contain the same wine. The eventual service contract must either require a RackItem identifier in that case or reject the ambiguous request. A wine with unlocated stock may be consumed without clearing a RackItem.

## Required implementation safeguards

The following are release blockers, not optional refinements:

- **Exact serialization:** validate the complete Order JSON, including `dt`, `tc`, `tm`, `tp`, `sid`, identifier format and omitted-versus-null fields. Do not infer missing native fields from the existence of an APK helper.
- **Client version field:** the analyzed APK sends `Version=703`, while the integration currently sends `611`. The public server's `SyncRequest`/`RequestBase` model does not declare a `Version` property, and the sync controller does not use such a field for version negotiation. The difference alone does not demonstrate a wire-protocol change. Keep the distinction between app/client build version and the actual synchronization schema; validate any undocumented gateway-side behavior before changing it.
- **Reference types:** the public server enum still maps `RackItem=112` and `Order=113`. The current `Order` model also exposes fields beyond the minimal stock movement (`ve`, `up`, `cy`, `oc`, `ap`, `sk`, `wn`, `pu`); their omission/default behavior must be established from the APK's actual serialized Order before writing.
- **Self-filtering/readback:** do not assume a same-Device resynchronization returns submitted objects. First test whether a follow-up read-only sync with a different `Device` can retrieve them; if the authentication/signature service rejects that identity, use a rigorously tested local commit/reconciliation strategy instead.
- **Ambiguous network outcomes:** a timeout can occur after PLOUD has saved an object but before Home Assistant receives the response. Blind retries with newly generated Order IDs could create duplicate consumption records. The implementation needs a stable operation identifier and a proven idempotent retry/reconciliation strategy.
- **Atomic local state:** do not publish or persist a partially applied consumption. The Order and optional RackItem update must be committed together, with the coordinator's cursor and stock aggregates kept consistent.
- **Concurrency:** serialize a consumption against synchronization and other consumption actions for the same config entry. Validate the wine and position against the latest committed cellar snapshot.
- **Failure behavior:** a rejected request must leave local inventory unchanged. An uncertain outcome must be surfaced distinctly and must not be reported as a confirmed consumption.
- **Entry isolation:** use only the selected config entry's token, device identifier, HTTP session and coordinator.
- **Privacy:** never log credentials, signatures, request bodies, wine identifiers or RackItem identifiers.

## Implementation sequence

1. Complete protocol-level tests for Order and RackItem serialization and server acceptance.
2. Validate the secondary-Device readback strategy, including external authentication and signature verification.
3. Add a dedicated write method without changing the existing read-only synchronization behavior.
4. Add a coordinator operation that serializes the action, handles the server acknowledgement, performs the validated readback, and persists the resulting cellar atomically. Use a local commit/reconciliation fallback only if the readback strategy proves unavailable.
5. Expose a Home Assistant service for consuming one bottle, with explicit config-entry and wine selection and an optional RackItem identifier. If several physical RackItems contain the wine and none is supplied, reject the request with the matching locations so the caller can choose; do not select one automatically. If no physical RackItem is associated with the stock, allow an Order-only consumption.
6. Add tests for successful consumption, empty positions, missing wines, ambiguous positions, unlocated stock, incomplete Orders history, concurrent sync, server rejection, timeout-after-commit and duplicate prevention.
7. Keep the action undocumented as available until the full CI matrix and protocol tests pass.

## Source references

- [PLOUD Order model](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/Order.cs)
- [PLOUD RackItem model](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/RackItem.cs)
- [PLOUD SyncObjects](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/SyncObjects.cs)
- [PLOUD Cellar synchronization query](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/Cellar.cs)
- [PLOUD synchronization service](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Api/Code/Services/SyncService.cs)
- [Public PLOC JavaScript SDK](https://github.com/PLOC-app/ploc-app-js-sdk)
