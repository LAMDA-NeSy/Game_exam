# Backorder Storehouse

Each exam has one fixed instance. The full objective earns 1, any other valid outcome earns 0. All 12 scores have equal weight.

| Exam | Goal | Decisions | Seconds | Reference |
|---|---|---:|---:|---|
| 1. [inbound](sortdock-inbound-i01-standard/) | Complete all 4 orders in sequence on level 1 with a final score of at least 60. | 26 | 202 | [Win](../../../docs/demos/sortdock/inbound-win.mp4) |
| 2. [parcel](sortdock-parcel-i01-standard/) | Complete all 8 orders in sequence on level 2 with a final score of at least 150. | 38 | 194 | [Win](../../../docs/demos/sortdock/parcel-win.mp4) |
| 3. [queue](sortdock-queue-i01-standard/) | Adapter scheduling variant, level 3. Deliver all 12 parcels for 240 points with at most 8 rack changes. | 36 | 186 | [Win](../../../docs/demos/sortdock/queue-win.mp4) |
| 4. [customs](sortdock-customs-i01-standard/) | Adapter scheduling variant, level 4. Deliver all 16 parcels for 320 points with at most 9 rack changes. Meet every dispatch window. | 45 | 178 | [Win](../../../docs/demos/sortdock/customs-win.mp4) |
| 5. [freight](sortdock-freight-i01-standard/) | Adapter scheduling variant, level 5. Deliver all 20 parcels for 400 points with at most 12 rack changes. Meet every dispatch window. Respect dock spacing. | 57 | 170 | [Win](../../../docs/demos/sortdock/freight-win.mp4) |
| 6. [transfer](sortdock-transfer-i01-standard/) | Adapter scheduling variant, level 6. Deliver all 24 parcels for 480 points with at most 13 rack changes. Meet every dispatch window. Respect dock spacing. | 70 | 162 | [Win](../../../docs/demos/sortdock/transfer-win.mp4) |
| 7. [rush](sortdock-rush-i01-standard/) | Adapter scheduling variant, level 7. Deliver all 28 parcels for 560 points with at most 16 rack changes. Meet every dispatch window. Respect dock spacing. | 78 | 154 | [Win](../../../docs/demos/sortdock/rush-win.mp4) |
| 8. [terminal](sortdock-terminal-i01-standard/) | Adapter scheduling variant, level 8. Deliver all 32 parcels for 640 points with at most 17 rack changes. Meet every dispatch window. Respect dock spacing. | 92 | 146 | [Win](../../../docs/demos/sortdock/terminal-win.mp4) |
| 9. [warehouse](sortdock-warehouse-i01-standard/) | Adapter scheduling variant, level 9. Deliver all 36 parcels for 720 points with at most 23 rack changes. Meet every dispatch window. Respect dock spacing. | 108 | 138 | [Win](../../../docs/demos/sortdock/warehouse-win.mp4) |
| 10. [nightshift](sortdock-nightshift-i01-standard/) | Adapter scheduling variant, level 9. Deliver all 36 parcels for 720 points with at most 22 rack changes. Meet every dispatch window. Respect dock spacing. Avoid all 2 dock closures. | 104 | 130 | [Win](../../../docs/demos/sortdock/nightshift-win.mp4) |
| 11. [airbridge](sortdock-airbridge-i01-standard/) | Adapter scheduling variant, level 9. Deliver all 36 parcels for 720 points with at most 22 rack changes. Meet every dispatch window. Respect dock spacing. Avoid all 4 dock closures. | 107 | 122 | [Win](../../../docs/demos/sortdock/airbridge-win.mp4) |
| 12. [lastcall](sortdock-lastcall-i01-standard/) | Adapter scheduling variant, level 9. Deliver all 36 parcels for 720 points with at most 24 rack changes. Meet every dispatch window. Respect dock spacing. Avoid all 6 dock closures. | 112 | 114 | [Win](../../../docs/demos/sortdock/lastcall-win.mp4) |

[Loss control](../../../docs/demos/sortdock/inbound-loss.mp4) · [Engine and setup](../../benchmarks/sortdock/README.md)
