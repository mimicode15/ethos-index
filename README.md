# Ethos Index

**Created by Joy Ashby**

Ethos Index is a mobile app that empowers teens and young adults to make sustainable, ethical, and budget-friendly fashion choices in real time. It pairs a searchable index of popular brands—rated on ethics (0–100) and affordability (Tiers 1–3)—with a live clothing tag scanner that decodes fabric quality and recalculates impact for thrifted finds.

## Core Features
1. **Searchable Ethos & Affordability Index:** Filterable directory of teen/young-adult brands scored `0–100` across *Labor & Wages*, *Material Sustainability*, and *Environmental Transparency*, paired with Affordability Tiers `1 ($)` to `3 ($$$)`.
2. **Smart Tag Scanner (OCR + Material Analyzer):** Scans garment neck or care tags via phone camera to detect brand name, fiber composition, and country of origin.
3. **"Thrift vs. New" Context Toggle:** One-tap switch that recalculates a garment's sustainability footprint and awards a "Circular Win" badge for secondhand pieces.
4. **Budget-Matched Ethical Alternatives:** Suggests higher-scoring brands within the same or lower affordability tier plus secondhand search prompts.
5. **Personal Closet & Impact Tracker ("My Ethos"):** Logs scanned garments to track average closet Ethos Score and thrifted-to-new ratio.

## Visual Identity
- **Background:** Warm Cream (`#FAF6F0`)
- **Primary Accent (High Ethos / Thrift):** Botanical Sage Green (`#5F7A61`)
- **Secondary Accent (Alerts / Low Ethos):** Deep Rich Red (`#7A2424`)
- **Primary Text:** Warm Dark Honey Brown (`#3B2818`)
- **Typography:** *Playfair Display* (Headings) & *DM Sans* (Body/UI)

## Tech Stack
- **Mobile Frontend:** React Native with Expo & Expo Router (tested via Expo Go)
- **Backend API:** Python & FastAPI
- **OCR & Matching:** EasyOCR & RapidFuzz
- **Database:** SQLite via SQLAlchemy
