import great_expectations as gx
from etl.expectations import (
    customers,
    orders,
    products,
)

EXPECTATION_MAP = {
    "customers": customers.validate,
    "orders": orders.validate,
    "products": products.validate,
}

def validate_dataframe(table_name, dataframe):

    if table_name not in EXPECTATION_MAP:
        return
    context = gx.get_context()

    datasource = context.data_sources.add_pandas(
        name=f"{table_name}_source"
    )

    batch = datasource.read_dataframe(dataframe)
    EXPECTATION_MAP[table_name](batch)