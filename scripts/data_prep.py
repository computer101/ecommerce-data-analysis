from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s", force=True)
log = logging.getLogger("olist")


def find_data_dir() -> Path:
    """Find data/ from the current folder upwards, so the notebook runs from any project folder."""
    for folder in [Path.cwd(), *Path.cwd().parents]:
        if (folder / "data" / "olist_orders_dataset.csv").exists():
            return folder / "data"
    raise FileNotFoundError("data/olist_orders_dataset.csv not found in this folder or any parent folder")


DATA_DIR = find_data_dir()
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


ID = r"[0-9a-f]{32}"
ZIP = r"[0-9]{5}"
STATE = r"[A-Z]{2}"


@dataclass(frozen=True)
class TableSpec:
    """What one CSV file must look like."""

    file: str
    columns: tuple[str, ...]
    key: tuple[str, ...]                                     # identifies one row; empty if the raw file has no key
    integers: tuple[str, ...] = ()
    decimals: tuple[str, ...] = ()
    dates: tuple[str, ...] = ()
    optional: tuple[str, ...] = ()                           # columns that may be blank
    patterns: dict[str, str] = field(default_factory=dict)   # column -> format every value must follow


SPECS: dict[str, TableSpec] = {
    "customers": TableSpec(
        file="olist_customers_dataset.csv",
        columns=("customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"),
        key=("customer_id",),
        patterns={"customer_id": ID, "customer_unique_id": ID, "customer_zip_code_prefix": ZIP, "customer_state": STATE},
    ),
    "sellers": TableSpec(
        file="olist_sellers_dataset.csv",
        columns=("seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"),
        key=("seller_id",),
        patterns={"seller_id": ID, "seller_zip_code_prefix": ZIP, "seller_state": STATE},
    ),
    "category_translation": TableSpec(
        file="product_category_name_translation.csv",
        columns=("product_category_name", "product_category_name_english"),
        key=("product_category_name",),
    ),
    "products": TableSpec(
        file="olist_products_dataset.csv",
        columns=(
            "product_id", "product_category_name", "product_name_lenght", "product_description_lenght",
            "product_photos_qty", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm",
        ),
        key=("product_id",),
        integers=(
            "product_name_lenght", "product_description_lenght", "product_photos_qty", "product_weight_g",
            "product_length_cm", "product_height_cm", "product_width_cm",
        ),
        optional=(
            "product_category_name", "product_name_lenght", "product_description_lenght", "product_photos_qty",
            "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm",
        ),
        patterns={"product_id": ID},
    ),
    "geolocation": TableSpec(
        file="olist_geolocation_dataset.csv",
        columns=(
            "geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state",
        ),
        key=(),
        decimals=("geolocation_lat", "geolocation_lng"),
        patterns={"geolocation_zip_code_prefix": ZIP, "geolocation_state": STATE},
    ),
    "orders": TableSpec(
        file="olist_orders_dataset.csv",
        columns=(
            "order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_approved_at",
            "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date",
        ),
        key=("order_id",),
        dates=(
            "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
            "order_delivered_customer_date", "order_estimated_delivery_date",
        ),
        optional=("order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date"),
        patterns={"order_id": ID, "customer_id": ID},
    ),
    "order_items": TableSpec(
        file="olist_order_items_dataset.csv",
        columns=("order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date", "price", "freight_value"),
        key=("order_id", "order_item_id"),
        integers=("order_item_id",),
        decimals=("price", "freight_value"),
        dates=("shipping_limit_date",),
        patterns={"order_id": ID, "product_id": ID, "seller_id": ID},
    ),
    "order_payments": TableSpec(
        file="olist_order_payments_dataset.csv",
        columns=("order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value"),
        key=("order_id", "payment_sequential"),
        integers=("payment_sequential", "payment_installments"),
        decimals=("payment_value",),
        patterns={"order_id": ID},
    ),
    "order_reviews": TableSpec(
        file="olist_order_reviews_dataset.csv",
        columns=(
            "review_id", "order_id", "review_score", "review_comment_title", "review_comment_message",
            "review_creation_date", "review_answer_timestamp",
        ),
        key=("review_id", "order_id"),
        integers=("review_score",),
        dates=("review_creation_date", "review_answer_timestamp"),
        optional=("review_comment_title", "review_comment_message"),
        patterns={"review_id": ID, "order_id": ID},
    ),
}

# (table, column, table it points to, column there): every value must exist in the other table
LINKS = [
    ("orders", "customer_id", "customers", "customer_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id"),
    ("order_items", "seller_id", "sellers", "seller_id"),
    ("order_payments", "order_id", "orders", "order_id"),
    ("order_reviews", "order_id", "orders", "order_id"),
    ("products", "product_category_name", "category_translation", "product_category_name"),
]

ORDER_STATUSES = {"created", "approved", "invoiced", "processing", "shipped", "delivered", "canceled", "unavailable"}
PAYMENT_TYPES = {"credit_card", "boleto", "voucher", "debit_card", "not_defined"}

# Rectangle around Brazil including its Atlantic islands. Outside knowledge, not from the data.
BRAZIL_LAT = (-33.8, 5.3)
BRAZIL_LNG = (-74.0, -28.8)

# Categories missing from the translation file. Translated by hand.
UNKNOWN_CATEGORY = "unknown"
EXTRA_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "small_appliances_kitchen_and_food_preparation",
    UNKNOWN_CATEGORY: UNKNOWN_CATEGORY,
}

MONEY_TOLERANCE = 0.01


class DataQualityError(Exception):
    """The data breaks a rule that the later stages depend on."""


def require(condition: bool, message: str) -> None:
    """Stop the pipeline if a rule is broken. Unlike assert, this cannot be switched off."""
    if not condition:
        raise DataQualityError(message)


@dataclass
class QualityLog:
    """Collects known problems and what was done about them."""

    entries: list[dict] = field(default_factory=list)

    def add(self, table: str, problem: str, rows: int, action: str) -> None:
        if rows:
            self.entries.append({"table": table, "problem": problem, "rows": int(rows), "action": action})

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.entries, columns=["table", "problem", "rows", "action"])


def load_raw(name: str) -> pd.DataFrame:
    """Read one file with every value as text, and check that its columns are the expected ones."""
    spec = SPECS[name]
    raw = pd.read_csv(DATA_DIR / spec.file, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    require(tuple(raw.columns) == spec.columns, f"{name}: unexpected columns {list(raw.columns)}")
    require(len(raw) > 0, f"{name}: the file is empty")
    return raw


def convert_types(name: str, raw: pd.DataFrame) -> pd.DataFrame:
    """Trim spaces, mark blanks as missing and convert types. A value that does not fit raises an error."""
    spec = SPECS[name]
    table = raw.apply(lambda column: column.str.strip()).replace("", pd.NA)
    try:
        for col in spec.integers:
            table[col] = pd.to_numeric(table[col]).astype("Int64")   # Int64 allows missing values
        for col in spec.decimals:
            table[col] = pd.to_numeric(table[col]).astype("float64")
        for col in spec.dates:
            table[col] = pd.to_datetime(table[col], format=DATE_FORMAT)
    except (ValueError, TypeError) as error:
        raise DataQualityError(f"{name}.{col}: a value cannot be converted ({error})") from error
    return table


def check_key(name: str, table: pd.DataFrame, key: list[str]) -> None:
    """Check that the key is filled in and identifies exactly one row."""
    if not key:
        return
    require(table[key].notna().all().all(), f"{name}: missing value in the key {key}")
    repeated = table.duplicated(key).sum()
    require(repeated == 0, f"{name}: {repeated} rows repeat the key {key}")


def clean_category_translation(translation: pd.DataFrame) -> pd.DataFrame:
    """Add the categories that the translation file does not contain."""
    known = set(translation["product_category_name"])
    extra = [(name, english) for name, english in EXTRA_TRANSLATIONS.items() if name not in known]
    return pd.concat([translation, pd.DataFrame(extra, columns=translation.columns)], ignore_index=True)


def clean_products(products: pd.DataFrame, translation: pd.DataFrame, quality: QualityLog) -> pd.DataFrame:
    """Label missing categories, add the English name and remove impossible weights."""
    products = products.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
    })

    no_category = products["product_category_name"].isna()
    quality.add("products", "no category", no_category.sum(), f"labelled '{UNKNOWN_CATEGORY}'")
    products["product_category_name"] = products["product_category_name"].fillna(UNKNOWN_CATEGORY)

    no_weight = (products["product_weight_g"] <= 0).fillna(False).astype(bool)
    quality.add("products", "weight of 0 g", no_weight.sum(), "weight set to missing")
    products.loc[no_weight, "product_weight_g"] = pd.NA

    english = translation.set_index("product_category_name")["product_category_name_english"]
    products["product_category_name_english"] = products["product_category_name"].map(english)
    return products


def clean_geolocation(points: pd.DataFrame, quality: QualityLog) -> pd.DataFrame:
    """Reduce the points to one location per zip: the median position and the most common state."""
    copies = points.duplicated()
    quality.add("geolocation", "exact copy of another row", copies.sum(), "removed")
    points = points[~copies]

    inside = points["geolocation_lat"].between(*BRAZIL_LAT) & points["geolocation_lng"].between(*BRAZIL_LNG)
    quality.add("geolocation", "point outside Brazil", (~inside).sum(), "removed")
    points = points[inside]

    return points.groupby("geolocation_zip_code_prefix").agg(
        latitude=("geolocation_lat", "median"),
        longitude=("geolocation_lng", "median"),
        state=("geolocation_state", lambda states: states.mode().iloc[0]),
        point_count=("geolocation_lat", "size"),
    ).reset_index().rename(columns={"geolocation_zip_code_prefix": "zip_code_prefix"})


def clean_orders(orders: pd.DataFrame, quality: QualityLog) -> pd.DataFrame:
    """Flag orders whose dates are in an impossible order."""
    purchase = orders["order_purchase_timestamp"]
    carrier = orders["order_delivered_carrier_date"]
    delivered = orders["order_delivered_customer_date"]

    orders["has_impossible_dates"] = (carrier < purchase) | (delivered < carrier) | (delivered < purchase)
    quality.add("orders", "dates in an impossible order", orders["has_impossible_dates"].sum(), "flagged in has_impossible_dates")

    no_date = (orders["order_status"] == "delivered") & delivered.isna()
    quality.add("orders", "delivered without a delivery date", no_date.sum(), "kept, date left missing")
    return orders


def check_order_items(items: pd.DataFrame, orders: pd.DataFrame, quality: QualityLog) -> None:
    """Log shipping limits that lie after the last estimated delivery of any order."""
    late = items["shipping_limit_date"] > orders["order_estimated_delivery_date"].max()
    quality.add("order_items", "shipping limit after the end of the data", late.sum(), "kept, do not use shipping_limit_date for these")


def check_order_payments(payments: pd.DataFrame, quality: QualityLog) -> None:
    """Log payments with values that carry no information."""
    quality.add("order_payments", "payment of 0.00", (payments["payment_value"] == 0).sum(), "kept, totals are not affected")
    quality.add("order_payments", "0 installments", (payments["payment_installments"] == 0).sum(), "kept")


def check_order_reviews(reviews: pd.DataFrame, orders: pd.DataFrame, quality: QualityLog) -> None:
    """Log reviews that are shared between orders or older than the purchase."""
    shared = reviews.duplicated("review_id", keep=False)
    quality.add("order_reviews", "review attached to several orders", shared.sum(), "kept, count each review_id once")

    purchase = reviews["order_id"].map(orders.set_index("order_id")["order_purchase_timestamp"])
    early = reviews["review_creation_date"] < purchase
    quality.add("order_reviews", "review created before the purchase", early.sum(), "kept, do not use for time calculations")


def simplify_city(city: pd.Series) -> pd.Series:
    """Remove spaces, hyphens and apostrophes, so spelling variants of one name become equal."""
    return city.str.replace(r"[-'´ ]", "", regex=True)


def build_city_names(customers: pd.DataFrame, sellers: pd.DataFrame) -> pd.Series:
    """Return the preferred spelling for each (state, simplified city)."""
    cities = pd.concat([
        customers[["customer_state", "customer_city"]].set_axis(["state", "city"], axis=1),
        sellers[["seller_state", "seller_city"]].set_axis(["state", "city"], axis=1),
    ])
    counts = cities.groupby(["state", "city"]).size().reset_index(name="rows")
    counts["simplified"] = simplify_city(counts["city"])
    counts["has_apostrophe"] = counts["city"].str.contains("'")   # decides ties: d'oeste before d oeste
    best = counts.sort_values(["rows", "has_apostrophe", "city"], ascending=[False, False, True])
    return best.drop_duplicates(["state", "simplified"]).set_index(["state", "simplified"])["city"]


def add_clean_city(table: pd.DataFrame, prefix: str, city_names: pd.Series) -> pd.DataFrame:
    """Add <prefix>_city_clean with the preferred spelling."""
    keys = pd.MultiIndex.from_arrays([table[f"{prefix}_state"], simplify_city(table[f"{prefix}_city"])])
    table[f"{prefix}_city_clean"] = city_names.reindex(keys).to_numpy()
    return table


def clean_locations(
    customers: pd.DataFrame, sellers: pd.DataFrame, geolocation: pd.DataFrame, quality: QualityLog
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Add the _clean columns to customers and sellers, and log zips without a location."""
    city_names = build_city_names(customers, sellers)
    zip_state = geolocation.set_index("zip_code_prefix")["state"]
    results = []

    for name, prefix, table in [("customers", "customer", customers), ("sellers", "seller", sellers)]:
        table = add_clean_city(table, prefix, city_names)
        changed = table[f"{prefix}_city_clean"] != table[f"{prefix}_city"]
        quality.add(name, "city spelled in more than one way", changed.sum(), f"common spelling in {prefix}_city_clean")

        state_of_zip = table[f"{prefix}_zip_code_prefix"].map(zip_state)
        quality.add(name, "zip without a location", state_of_zip.isna().sum(), "kept, will be missing from maps")

        wrong_state = state_of_zip.notna() & (state_of_zip != table[f"{prefix}_state"])
        if name == "sellers":
            table["seller_state_clean"] = table["seller_state"].mask(wrong_state, state_of_zip)
            quality.add(name, "state differs from the state of the zip", wrong_state.sum(), "corrected in seller_state_clean")
        else:
            quality.add(name, "state differs from the state of the zip", wrong_state.sum(), "kept")
        results.append(table)

    return results[0], results[1]


def validate_tables(tables: dict[str, pd.DataFrame], raw_rows: dict[str, int]) -> None:
    """Check row counts, keys, required values, formats and allowed values, then the links between tables."""
    for name, spec in SPECS.items():
        table = tables[name]
        key = ["zip_code_prefix"] if name == "geolocation" else list(spec.key)
        check_key(name, table, key)

        if name == "geolocation":
            require(table.notna().all().all(), "geolocation: missing values")
            require(table["zip_code_prefix"].str.fullmatch(ZIP).all(), "geolocation: invalid zip")
            continue

        expected = raw_rows[name]
        if name == "category_translation":
            require(len(table) >= expected, f"{name}: rows were lost")
        else:
            require(len(table) == expected, f"{name}: {expected} rows became {len(table)}")

        for col in set(spec.columns) - set(spec.optional):
            require(table[col].notna().all(), f"{name}.{col}: missing values in a required column")
        for col, pattern in spec.patterns.items():
            require(table[col].str.fullmatch(pattern).all(), f"{name}.{col}: value with an invalid format")

    require(set(tables["orders"]["order_status"]) <= ORDER_STATUSES, "orders: unknown order_status")
    require(set(tables["order_payments"]["payment_type"]) <= PAYMENT_TYPES, "order_payments: unknown payment_type")
    require(tables["order_reviews"]["review_score"].between(1, 5).all(), "order_reviews: score outside 1 to 5")
    require((tables["order_items"]["price"] > 0).all(), "order_items: price of 0 or less")
    require((tables["order_items"]["freight_value"] >= 0).all(), "order_items: negative freight")
    require((tables["order_payments"]["payment_value"] >= 0).all(), "order_payments: negative payment")
    require(tables["products"]["product_category_name_english"].notna().all(), "products: category without an English name")

    for child, col, parent, parent_col in LINKS:
        missing = (~tables[child][col].isin(tables[parent][parent_col])).sum()
        require(missing == 0, f"{child}.{col}: {missing} values not found in {parent}")


def build_order_summary(tables: dict[str, pd.DataFrame], quality: QualityLog) -> pd.DataFrame:
    """Build one row per order with customer, delivery, money and review information."""
    orders = tables["orders"]

    items = tables["order_items"].groupby("order_id").agg(
        item_count=("order_item_id", "size"),
        seller_count=("seller_id", "nunique"),
        price_total=("price", "sum"),
        freight_total=("freight_value", "sum"),
    )
    items["items_total"] = items["price_total"] + items["freight_total"]
    payments = tables["order_payments"].groupby("order_id").agg(payment_total=("payment_value", "sum"))
    reviews = tables["order_reviews"].groupby("order_id").agg(review_score_average=("review_score", "mean"))

    customers = tables["customers"][
        ["customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city_clean", "customer_state"]
    ]
    summary = orders.merge(customers, on="customer_id", how="left", validate="one_to_one")
    for part in (items, payments, reviews):
        summary = summary.merge(part, left_on="order_id", right_index=True, how="left", validate="one_to_one")

    money = ["price_total", "freight_total", "items_total", "payment_total"]
    summary[money] = summary[money].round(2)
    summary["item_count"] = summary["item_count"].fillna(0).astype("Int64")
    summary["seller_count"] = summary["seller_count"].fillna(0).astype("Int64")
    summary["review_score_average"] = summary["review_score_average"].astype("float64")
    summary["payment_difference"] = (summary["payment_total"] - summary["items_total"]).round(2)

    purchase = summary["order_purchase_timestamp"]
    delivered = summary["order_delivered_customer_date"]
    usable = delivered.notna() & ~summary["has_impossible_dates"]
    summary["order_month"] = purchase.dt.to_period("M").dt.to_timestamp()
    summary["delivery_days"] = ((delivered - purchase).dt.total_seconds() / 86400).round(2).where(usable)
    late = delivered.dt.normalize() > summary["order_estimated_delivery_date"].dt.normalize()
    summary["is_late"] = late.astype("boolean").where(usable)

    summary = summary.sort_values(["order_purchase_timestamp", "order_id"], ignore_index=True)
    summary["customer_order_number"] = summary.groupby("customer_unique_id").cumcount() + 1

    require(len(summary) == len(orders), "order_summary: rows were lost or repeated")
    require(summary["order_id"].is_unique, "order_summary: repeated order_id")
    for col, source, amount in [
        ("price_total", "order_items", "price"),
        ("freight_total", "order_items", "freight_value"),
        ("payment_total", "order_payments", "payment_value"),
    ]:
        gap = abs(summary[col].sum() - tables[source][amount].sum())
        require(gap < 1, f"order_summary: {col} differs from {source} by {gap:.2f}")

    quality.add("order_summary", "order without items", (summary["item_count"] == 0).sum(), "kept, totals missing")
    quality.add("order_summary", "order without a payment", summary["payment_total"].isna().sum(), "kept, total missing")
    differs = summary["payment_difference"].abs() > MONEY_TOLERANCE
    quality.add("order_summary", "payment differs from prices plus freight", differs.sum(), "kept, see payment_difference")
    return summary


def run_pipeline() -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """Run all stages. Returns the tables that are ready for DuckDB, and the quality log."""
    quality = QualityLog()

    tables: dict[str, pd.DataFrame] = {}
    raw_rows: dict[str, int] = {}
    for name in SPECS:
        raw = load_raw(name)
        raw_rows[name] = len(raw)
        tables[name] = convert_types(name, raw)
        check_key(name, tables[name], list(SPECS[name].key))   # cleaning relies on unique keys
        log.info("loaded %-21s %9s rows", name, f"{len(raw):,}")

    tables["category_translation"] = clean_category_translation(tables["category_translation"])
    tables["products"] = clean_products(tables["products"], tables["category_translation"], quality)
    tables["geolocation"] = clean_geolocation(tables["geolocation"], quality)
    tables["orders"] = clean_orders(tables["orders"], quality)
    tables["customers"], tables["sellers"] = clean_locations(
        tables["customers"], tables["sellers"], tables["geolocation"], quality
    )
    check_order_items(tables["order_items"], tables["orders"], quality)
    check_order_payments(tables["order_payments"], quality)
    check_order_reviews(tables["order_reviews"], tables["orders"], quality)

    validate_tables(tables, raw_rows)
    log.info("validation passed for %d tables", len(tables))

    tables["order_summary"] = build_order_summary(tables, quality)
    log.info("prepared order_summary with %s rows", f"{len(tables['order_summary']):,}")
    return tables, quality.to_frame()


tables, quality_report = run_pipeline()
