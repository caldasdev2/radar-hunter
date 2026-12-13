# Roadmap

- Phase 1: local RSS/Atom ingestion, explicit BRL price extraction, SQLite history, deduplication, manual synchronization. Implemented in the community backend; test results pending verification.
- Phase 2: documented official APIs and feeds for additional providers; respect quotas and terms.
- Phase 3: store-page validation using permitted structured data, stock and checkout context.
- Phase 4: product identity across stores, price comparisons, freight, Pix, coupons, subscriptions and confidence indicators.
- Phase 5: target-price and stock alerts, Telegram adapter, notification deduplication.
- Phase 6: connect the legacy frontend to real API contracts; never mislabel synthetic examples.
- Phase 7: scheduling, authentication and isolation for multi-user use, observability, backup and deployment security.

No automatic purchasing or fabricated historical data. Each additional provider requires its own authorization and source validation.
