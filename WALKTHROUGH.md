# Five-minute walkthrough

## 0:00–0:40 | State the decision

Open the [Streamlit dashboard](https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/) and start on **Overview** with **Night** selected. Explain that ₹48.71 per delivery remains after paying riders and packaging. Shifts cost another ₹70.23, so the network loses ₹21.52 per order. Four markets have the same scheduled store cost, but very different volumes.

## 0:40–1:25 | Defend one cleaning decision

An order stamped 20:00 UTC on 27 September is 01:30 IST on 28 September. That illustrative example moves across the date, launch and night boundaries. In the actual file 201 raw events cross the launch cutoff after conversion. Normalize before filtering. A full-row duplicate check removes only 1,133 copies. Normalized event IDs expose 3,702. Avoid stripping the refund suffix before deduplication because it would merge distinct events.

## 1:25–2:10 | Show how the margin works

Open report page 3 and the calendar CSV. Start with the supplied revenue rule of 22% of the discounted basket plus the fee. Use unrounded values. Subtract the rider's IST hourly rate and ₹7 packaging. The 16 enabled stores over 56 calendar nights cost ₹2,060,800. For an occupied shift divide ₹2,300 by its total order count. An empty shift gets a ledger expense with no order. An independent check subtracts the full budget once from summed variable margin.

A reviewer might ask why the refund was not deducted from contribution. The supplied revenue contract uses GMV less discount. Refunds instead reduce net GMV. Reversing the goods margin on refunds would make nights lose ₹24.36 per order. The recommendation survives.

## 2:10–3:20 | Explain the trial and how it could be wrong

Use Fee experiment. The numerator is 15,754 free orders versus 13,589 control orders. The denominators are 21,098 and 20,902 assigned users, including nonbuyers. The ratio of the per-user means minus one is 14.8550% at four decimal places. The conversion interval crosses zero. This is consistent with frequency growth concentrated among buyers. It does not prove which particular buyers changed behavior.

Use user-level variance because orders from one buyer are correlated. The control group could also order overnight. The trial says what happened when the fee was waived, not what opening night delivery caused. Shared queues can create spillovers. There was a small tenure imbalance, but controlling for it and prior behavior leaves the primary result essentially unchanged. The week 8 estimate spans meaningful effects in both directions.

## 3:20–4:10 | Demonstrate the dashboard

Choose Mumbai, Night, W2, Free delivery. Expect 647 orders, 535 buyers and 18.88% repeat. Choose SMUM02 for 161 orders. Reset and switch to Day to see ₹97.17 contribution. In Ask the data, try “Which city has the lowest night margin?” and “Compare free vs control night orders in Mumbai week 2”.

## 4:10–5:00 | Challenge the recommendation

A paid city needs ₹2,300 divided by variable CM per paid order to break even each night. Mumbai needs around 37.14 deliveries per shift and is projected at 36.70. Set a four-week test, require nonnegative cumulative contribution and a proposed 80% service floor. In the weaker cities, check what contracts actually allow Finance to save. The 14,152-order planning forecast assumes unchanged policy. Refit it after any fee or coverage change.

## AI judgment

The first pass treated 900 test records as customer-integrity failures. A split by test flag showed zero production exceptions. The chat's initial ranking was also reversed. Explain how the independent pandas calculation, injected empty shift and automated JavaScript checks verify the fixes. Review these decisions yourself before presenting.
