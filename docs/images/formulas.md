

# Simulation

## Steps 

- TgtSS(t) = [Some safety stock policy]
- QtyOrdered(t)= Max(0, SumOfFCOverLT(t) + Backlog(t - 1) - OnHand(t - 1) - OnOrder(t - 1) + TgtSS(t))
- Receipts(t) = QtyOrdered(t - LT)
- Shipments(t) = MinOfLongs(Demand(t) + Backlog(t - 1), OnHand(t - 1) + Receipts(t))
- OnTimeShipments(t) = MaxOfLongs(0, Shipments(t) - Backlog(t - 1))
- OnHand(t) = OnHand(t - 1) + Receipts(t) - Shipments(t)
- Backlog(t) = Backlog(t - 1) + Demand(t) - Shipments(t)
- OnOrder(t) = OnOrder(t - 1) + QtyOrdered(t) - Receipts(t)
