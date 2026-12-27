# Money checks

**Applies when** the diff touches payments, prices, totals or credits. Grep the diff for:
`price|amount|total|tax|discount|coupon|refund|charge|payment|invoice|checkout|currency|cents|stripe|paypal|balance|credit|payout|subscription`

Read the diff, then only the files it names (the pricing helper, the webhook handler).
A finding quotes the exact `path:line` and gives the input that loses or makes money:
"2 items at 0.10 charge 0.30000000000000004". Compute that number, in a test or a
`node -e` one-liner, before you report it.

1. **Is money held in a float?** `parseFloat`, `Number(`, `* 1.2`, `toFixed` then compare,
   `REAL`/`FLOAT`/`DOUBLE` columns for amounts. Money is integer minor units or a decimal
   type. Float only for display is fine.
2. **Who decides the price?** Price, total, discount or quantity read from the request
   (`req.body.price`, form fields, URL params) and passed to the charge, instead of
   computed on the server from stored prices. Proof: trace request to charge call.
3. **Does rounding add up?** Rounding per line vs once on the total, mixed rounding modes,
   a split (tax, instalments, shares) whose parts don't sum to the whole. Proof: one
   input where the sum is off by a cent.
4. **Is the currency right?** Amounts in two currencies added; `* 100` / `/ 100` hardcoded
   for currencies with 0 or 3 decimals (JPY, KWD); amount stored without its currency.
5. **Can one click charge twice?** Charge call with no idempotency key; pay button not
   disabled while pending; retry wrapper around a charge; webhook that credits on every
   delivery without recording the event id. Providers redeliver webhooks; assume twice.
6. **Is "paid" set before money moved?** Order marked paid or goods sent on the client
   redirect (`success_url`, `?paid=1`) instead of the confirmed webhook or API status.
   Charge succeeds but the save after it can fail, with no way to reconcile.
7. **Can amounts go wrong-way?** Negative or zero quantity or amount accepted; discount over
   100%; coupon reused past its limit; refunds that sum above the payment; credit spent
   twice by two requests at once.
8. **Is every payment status handled?** Succeeded, failed, pending, refunded, disputed,
   cancelled, expired. A status that falls into an `else` or `default` meaning "paid" is a
   finding. Grep each status name across the handler.
9. **Is the changed money path tested with numbers?** A test with real amounts, a rounding
   edge and a failure case. None: a finding, with the test to add.

## Not findings
- Price display format, locale and symbol choices.
- Currencies or payment methods the app doesn't sell in.
- Floats in charts, estimates or analytics that never reach a charge or a balance.
- Provider SDK defaults the code doesn't change.
