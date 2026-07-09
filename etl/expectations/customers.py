import great_expectations as gx

def validate(batch):

    batch.validate(
        gx.expectations.ExpectColumnToExist(
            column="customer_id"
        )
    )

    batch.validate(
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="customer_id"
        )
    )

    batch.validate(
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="customer_id"
        )
    )

    batch.validate(
        gx.expectations.ExpectColumnToExist(
            column="customer_city"
        )
    )

    return True