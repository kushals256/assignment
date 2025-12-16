# Task 3: Database Design & ER Diagram

**Status**: Completed
**Date**: 2025-12-15

## 1. Schema Design (3NF)

We normalized the flat Titanic dataset into 4 relational tables to minimize redundancy and ensuring data integrity.

### Entities
1.  **`passengers`**: Stores atomic attributes of the person.
    - `passenger_id` (PK), `name`, `sex`, `age`, `siblings_spouses`, `parents_children`.
2.  **`tickets`**: Stores the contract details.
    - `ticket_number` (PK), `fare`, `class_id`, `cabin`, `port_id` (FK).
    - Note: This separates the *payment/ticket* from the *person*.
3.  **`ports`**: Lookup table for embarkation points.
    - `port_id` (PK) -> 'C', 'Q', 'S'.
4.  **`bookings`**: The associative entity linking Passengers to Tickets.
    - `booking_id` (PK), `passenger_id` (FK), `ticket_number` (FK), `is_survived`.
    - Handles the N:M relationship (one ticket can cover multiple people).

## 2. ER Diagram

```mermaid
erDiagram
    PASSENGER ||--o{ BOOKING : makes
    TICKET ||--o{ BOOKING : covers
    PORT ||--o{ TICKET : originates_from

    PASSENGER {
        int passenger_id PK
        varchar name
        varchar sex
        float age
        int siblings_spouses
    }

    TICKET {
        varchar ticket_number PK
        decimal fare
        int class_id
        varchar cabin
        char port_id FK
    }

    BOOKING {
        int booking_id PK
        int passenger_id FK
        varchar ticket_number FK
        boolean is_survived
    }

    PORT {
        char port_id PK
        varchar port_name
    }
```

## 3. SQL Implementation
- **Schema File**: [schema.sql](../sql/schema.sql)
- **Seed File**: [seed.sql](../sql/seed.sql)

### Constraints & Indexes
- **Primary Keys**: Defined for all tables.
- **Foreign Keys**: `bookings` -> `passengers`, `bookings` -> `tickets`, `tickets` -> `ports`.
- **Indexes**:
    - `idx_passengers_name`: Optimize search by name.
    - `idx_tickets_fare`: Analytics on ticket prices.
    - `idx_bookings_ticket`: Fast join for ticket groups.

## 4. Verification
Schema was successfully applied to NeonDB via `scripts/apply_schema.py`.
Tables `passengers`, `tickets`, `bookings`, `ports` verified.
