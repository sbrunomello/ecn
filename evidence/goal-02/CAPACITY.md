# E01 pilot capacity proposal · awaiting owner approval

The operational alternative uses local disks 0 and 1. Windows reported C: on disk 0 and D: on disk 1. The survey found 33,237,704,704 free bytes on C: and 331,143,442,432 on D:. Propose 8 GiB staging and 16 GiB mirror on C:, plus 16 GiB primary on D:. The owner must approve actual paths, access controls and independent quotas. These figures describe available space, without a reservation.

## Measurements and uncertainty

The public fixed fixture ran 33 episodes per method under AppContainer. The raw ten-method suite plus one extra ECN copy for the renaming estimate occupied 21,553,778 bytes. This includes the actual journals and snapshots. The six paired micro cells used 37,812,929 bytes on one fixture. Four repetitions of the latter would use 151,251,716 bytes.

For each physical method, multiply observed JSONL bytes by 20 for the event-count ratio and the largest observed snapshot by 640 for the episode count. Add one ECN estimate per world for renaming. Multiply by four worlds. This yields 1,965,729,840 bytes for main and rename jobs. Adding the six micro cells gives 2,116,981,556 bytes, about 1.97 GiB before compression. The computation excludes headers, summaries and later growth of model and audit histories. A single short fixture is an uncertain planning input. The actual 32 epochs could produce much larger checkpoint and B4 selection histories. No pilot or confirmatory estimate is inferred from this measurement.

## Hard stops

Reserve 4 GiB per destination for ancillary evidence and failures. Limit the remaining unique uncompressed job payload to 12 GiB. At each group boundary require at least 1 GiB of headroom for each physical job in that group, plus the remaining ancillary reserve. Charge stored payload and manifests to each destination and count raw payload separately. Require both physical copies to pass verification before releasing staging. Stop before exceeding the approved capacity or any protocol limit. Keep the journal prefix, failed jobs and unstarted IDs. No retry, extra world or shortened schedule is authorized. If the work does not fit, require an owner-reviewed protocol decision before any new attempt.

A complete pilot is needed for central and stress estimates. This proposal covers pilot storage only. The full program still requires separate approval.
