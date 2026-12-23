# Private service acceptance

- Deny anonymous access to listings, generated copy and private image objects. Check anonymous, unflagged and authorised buyer sessions separately. Keep write privileges with the publisher.
- Upsert by stable identity. Repeating a sync must preserve record counts and parent links. Reject orphaned generated copy.
- Test both export functions with absent and invalid feed credentials. Expect denial. Valid requests must limit inventory to their designated cohort and exclude raw storage paths and credentials.
- Join market aggregates by community and bedroom count. Retain period, unit and sample size. Suppress appreciation below ten usable sales in either period. Verify the [calculation rules](../PRD.md#invest) before export.
