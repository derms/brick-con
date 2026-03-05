# Industry Standard Data Models

Reference guide for aligning common data models with industry-recognized standards.

## Retail / Commerce

### NRF (National Retail Federation) Data Model

Core entities:
- **Customer** - Demographics, loyalty, segments, lifetime value
- **Transaction** - Sales, returns, exchanges with line items
- **Item/Product** - SKU, category hierarchy, attributes, pricing
- **Store/Location** - Physical and digital channels
- **Promotion** - Discounts, campaigns, coupons
- **Inventory** - Stock levels, replenishment, allocation

Recommended star schema:
```
dim_customer, dim_product, dim_store, dim_date, dim_promotion
fact_sales (grain: line item per transaction)
fact_inventory_snapshot (grain: product per store per day)
```

### Schema.org - Product/Commerce

Standard properties for commerce entities:
- `Product`: name, sku, brand, category, price, availability
- `Order`: orderNumber, orderDate, orderStatus, totalPrice
- `Customer/Person`: name, email, address, memberOf

## Financial Services

### FIBO (Financial Industry Business Ontology)

Core entities:
- **Legal Entity** - Organizations, individuals, roles
- **Financial Instrument** - Securities, derivatives, contracts
- **Contract** - Agreements, terms, obligations
- **Transaction** - Trades, payments, settlements
- **Account** - Customer accounts, balances, positions

Recommended star schema:
```
dim_entity, dim_instrument, dim_account, dim_date
fact_transactions (grain: one row per transaction)
fact_positions (grain: account per instrument per day)
fact_balances (grain: account per day)
```

### Basel III / Regulatory

Additional dimensions for regulatory reporting:
- Risk classification
- Asset quality categories
- Capital adequacy ratios

## Healthcare

### HL7 FHIR (Fast Healthcare Interoperability Resources)

Core resources:
- **Patient** - Demographics, identifiers, contacts
- **Encounter** - Visits, admissions, episodes of care
- **Observation** - Lab results, vitals, measurements
- **Condition** - Diagnoses, problems, health concerns
- **Medication** - Prescriptions, administrations, dispensing
- **Procedure** - Surgical, diagnostic, therapeutic procedures
- **Practitioner** - Healthcare providers

### OMOP CDM (Observational Medical Outcomes Partnership)

Standardized tables:
```
person, visit_occurrence, condition_occurrence,
drug_exposure, procedure_occurrence, measurement,
observation, death, cost
```

Recommended star schema:
```
dim_patient, dim_provider, dim_facility, dim_date, dim_diagnosis
fact_encounters (grain: one row per visit)
fact_observations (grain: one row per measurement)
fact_claims (grain: one row per claim line)
```

## Manufacturing

### ISA-95 / B2MML (Business to Manufacturing Markup Language)

Core entities:
- **Product Definition** - What to make (BOM, specifications)
- **Production Schedule** - When and how much to make
- **Production Performance** - What was actually made
- **Resource** - Equipment, materials, personnel
- **Process Segment** - Steps in manufacturing

Recommended star schema:
```
dim_product, dim_equipment, dim_material, dim_date, dim_shift
fact_production (grain: one row per production run)
fact_quality (grain: one row per quality check)
fact_downtime (grain: one row per downtime event)
```

## Telecommunications

### TM Forum SID (Shared Information/Data Model)

Core domains:
- **Customer** - Accounts, contacts, interactions
- **Product** - Offerings, specifications, pricing
- **Service** - Service instances, quality, SLAs
- **Resource** - Network elements, infrastructure
- **Revenue** - Billing, payments, adjustments

## General Purpose

### Schema.org

Universal entity types:
- `Person` - name, email, telephone, address, birthDate
- `Organization` - name, url, address, numberOfEmployees
- `Event` - name, startDate, endDate, location, organizer
- `Product` - name, sku, brand, price, category
- `Place` - name, address, geo coordinates

### Dublin Core

Metadata standard applicable to any dataset:
- title, creator, subject, description, publisher
- date, type, format, identifier, source, language

## Naming Conventions

### Table Naming
- Dimensions: `dim_<entity>` (singular: `dim_customer`, not `dim_customers`)
- Facts: `fact_<event>` (plural where natural: `fact_orders`, `fact_sales`)
- Bridges: `bridge_<relationship>` (`bridge_customer_product`)
- Staging: `stg_<source>_<table>` (`stg_postgres_clients`)

### Column Naming
- snake_case throughout
- Surrogate keys: `<table>_key` (`customer_key`)
- Natural keys: `<entity>_id` (`customer_id`)
- Foreign keys: match the dimension's surrogate key name
- Dates: `<event>_date` or `<event>_at` for timestamps
- Amounts: `<measure>_amount` or just the measure name
- Flags: `is_<condition>` (`is_active`, `is_current`)
