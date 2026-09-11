# Modeling assumptions

## Routing

The default router minimizes the sum of `latency_ms / delivery_probability` over enabled links. This is a transparent planning heuristic, not a full routing-protocol implementation.

## Packet delivery

Every attempted hop samples independently from the link probability using a seeded pseudorandom generator. A failed hop drops that packet; the next packet may choose a fresh route from the same topology.

## What must be calibrated before real claims

Real deployment conclusions require measured RSSI/SNR, topology, interference conditions, traffic patterns, firmware/MAC behavior, retry policy, hardware, energy measurements, and a documented collection period. None are included here.
