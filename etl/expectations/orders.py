import great_expectations as gx

def validate(batch):

    batch.validate(
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="order_id"
        )
    )

    batch.validate(
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="order_id"
        )
    )

    batch.validate(
        gx.expectations.ExpectColumnToExist(
            column="order_purchase_timestamp"
        )
    )

    return True