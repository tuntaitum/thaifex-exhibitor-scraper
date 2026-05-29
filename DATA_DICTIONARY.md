# Data Dictionary — THAIFEX–Anuga Asia 2026 Exhibitor Dataset

Full column reference for `thaifex_exhibitors_2026.csv` and `thaifex_exhibitors_2026_final.xlsx`.

Multi-value columns use **semicolon (`;`)** as a separator.

---

## Identity

| Column | Type | Description | Example |
|---|---|---|---|
| `name` | string | Official company name as registered with THAIFEX | `Bangkok Ranch Public Company Limited` |
| `country` | string | Company's home country | `Thailand` |
| `booth` | string | Assigned booth number at the show | `1-TT15` |
| `hall` | string | Hall number (1–12) | `1` |
| `id_object` | string | Jublia internal unique identifier for the company | `02414dd3477d48b9b153` |

---

## Categorisation

| Column | Type | Description | Example |
|---|---|---|---|
| `segment` | string | Primary product segment assigned by THAIFEX | `Meat` |
| `trade_show` | string | The sub-show within THAIFEX this company belongs to | `Fine Food` |

**Possible values for `segment` / `trade_show`:**
Bread & Bakery, Drinks, Fine Food, Food Technology, Frozen Food, Fruits & Vegetables, Meat, Rice, Seafood, Sweets & Confectionery

---

## Target Market

| Column | Type | Description | Example |
|---|---|---|---|
| `continents` | multi-value | Target export continents selected by the company | `AFRICA; ASIA; EUROPE` |
| `target_countries` | multi-value | Specific regions/countries within those continents | `South East Asia; China; Western Europe` |

**Possible values for `continents`:** AFRICA, AMERICA, ASIA, EUROPE, OCEANIA

**Sample values for `target_countries`:** South East Asia, China, India, Japan, Middle East, Western Europe, Northern Europe, Southern Europe, USA, Canada, Australia, New Zealand, Brazil, Russia, Turkiye, South Africa, and more.

---

## Distribution & Trends

| Column | Type | Description | Example |
|---|---|---|---|
| `distribution_channels` | multi-value | Sales channels the company targets | `Importer; Retailer; Supermarket; Wholesaler` |
| `trend_topics` | multi-value | Product trend labels the company has tagged themselves with | `Halal Food; Organic Products; Plant-based Proteins or Foods` |

**Possible values for `distribution_channels`:**
Bakery, Café, Catering, Department Store, Food Delivery, Franchise, Hotel & Resort, Importer, Mail Order, Manufacturers, Online Shop, Processors, Restaurants, Retailer, Supermarket, Wholesaler

**Possible values for `trend_topics`:**
Alternative Meat Proteins, Clean Label, Functional & Free-From Products, Franchise, Halal Food, Not Applicable, Organic Products, Plant-based Proteins or Foods, Private Labels, Ready-to-eat Products, Superfoods, Sustainably Produced or Packaged

---

## Product Categories

| Column | Type | Description | Example |
|---|---|---|---|
| `product_categories_l1` | multi-value | Top-level product categories | `Meat; Frozen Food` |
| `product_categories_l2` | multi-value | Detailed subcategories, formatted as `Parent > Subcategory` | `Meat (unprocessed) > Poultry; Meat products > Smoked sausage` |
| `food_technology` | multi-value | Food technology subcategories (only present for tech/equipment exhibitors) | `Food packaging technology; Cooling and refrigeration` |

**Possible values for `product_categories_l1`:**
Bread & Bakery, Drinks, Fine Food, Frozen Food, Fruits & Vegetables, Meat, Raw Materials Reagents and Additives, Ready-meals and Soup Products, Rice, Seafood, Sweets & Confectionery

**Sample values for `product_categories_l2`:**
Dairy > Cheese, Frozen Food > Ice cream, Meat (unprocessed) > Poultry, Non-alcoholic drinks > Mineral water, Wine and Sparkling Wine > Red wines, Dried fruit and vegetables > Almonds, etc.

**Possible values for `food_technology`:**
Analytics & hygiene, Beverage technology, Catering / Food Service Equipment, Confectionery technology, Cooling and refrigeration, Food packaging technology, Food preparation equipment and accessories, Food processing technology, Food Technology, Measurement & regulating systems, Refrigeration / Cold Storage, Vending Machine

---

## Company Profile

| Column | Type | Description | Example |
|---|---|---|---|
| `description` | string | Plain-text company description (HTML tags stripped) | `Bangkok Ranch is a leading producer of...` |
| `website` | string | Company website URL | `https://www.br-brgroup.com` |
| `instagram` | string | Instagram profile URL | `https://www.instagram.com/euagrifood/` |
| `linkedin` | string | LinkedIn company page URL | `https://www.linkedin.com/company/...` |
| `facebook` | string | Facebook page URL | `https://www.facebook.com/...` |

---

## Notes

- **Blank values** are common — many smaller exhibitors did not fill in all fields when applying to THAIFEX.
- **`product_categories_l2`** is the most granular field and the best one for detailed product-type analysis. It can contain 50–100 values for large pavilions (e.g. the EU Pavilion).
- **`target_countries`** reflects the company's self-reported export ambitions, not their actual distribution. Some companies select all regions.
- **`food_technology`** is only populated for companies exhibiting equipment or technology — it will be blank for food/beverage product companies.
- **Encoding:** The source data contained some garbled UTF-8 characters (e.g. `√©` instead of `é`). These have been corrected in the cleaned output files.
