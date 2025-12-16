# Task 2: Data Audit & Assessment

**Status**: Completed
**Date**: 2025-12-15
**Source**: Titanic Dataset (Google Sheet)

## 1. Data Overview
We successfully connected to the Google Sheet and analyzed 891 rows of passenger data.

### Key Statistics
- **Total Rows**: 891
- **Total Columns**: 12
- **Duplicates**: 0 (Clean unique records)

### Data Quality Issues
| Issue Type | Column | Count | Impact |
| :--- | :--- | :--- | :--- |
| **Missing Values** | `Cabin` | **687** (77%) | High impact. Most cabin data is lost. Attributes like "Deck" will be hard to extract reliably. |
| **Missing Values** | `Age` | 177 (20%) | Moderate impact. Imputation (e.g., median age) may be required for analysis. |
| **Missing Values** | `Embarked` | 2 (<1%) | Negligible. Can be filled with mode ('S'). |

## 2. Entity-Attribute-Relationship Table
To normalize this data (3NF), we should split the flat CSV into distinct entities.

### Proposed Entities

#### 1. Passenger
Represents the individual person.
- `PassengerId` (PK)
- `Name`
- `Sex`
- `Age`
- `SibSp` (Siblings/Spouse)
- `Parch` (Parents/Children)

#### 2. Ticket
Represents the travel contract. Values like `Pclass` and `Fare` are tied to the Ticket, not necessarily just the passenger.
- `TicketNumber` (PK)
- `Pclass`
- `Fare`
- `Cabin` (Nullable)
- `Embarked` (FK to Port)

#### 3. Booking (Join Table)
Connects Passengers to Tickets.
- `BookingId` (PK)
- `PassengerId` (FK)
- `TicketNumber` (FK)
- `Survived` (Boolean)

#### 4. Port (Lookup)
Standardizes the `Embarked` column.
- `PortID` (PK) - e.g., 'S', 'C', 'Q'
- `PortName` - Southampton, Cherbourg, Queenstown

## 3. Column Mapping Document

| Source Column (Google Sheet) | Target Table | Target Column | Data Type |
| :--- | :--- | :--- | :--- |
| `PassengerId` | `passengers` | `passenger_id` | Integer PK |
| `Name` | `passengers` | `name` | Varchar |
| `Sex` | `passengers` | `sex` | Varchar/Enum |
| `Age` | `passengers` | `age` | Float |
| `SibSp` | `passengers` | `siblings_spouses` | Integer |
| `Parch` | `passengers` | `parents_children` | Integer |
| `Ticket` | `tickets` | `ticket_number` | Varchar (PK) |
| `Fare` | `tickets` | `fare` | Decimal |
| `Pclass` | `tickets` | `class_id` | Integer |
| `Cabin` | `tickets` | `cabin` | Varchar (Nullable) |
| `Embarked` | `tickets` | `port_id` | Char(1) (FK) |
| `Survived` | `bookings` | `is_survived` | Boolean |

---
**Next Steps**: Task 3 - Create this schema in NeonDB.
