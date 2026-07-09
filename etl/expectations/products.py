import great_expectations as gx

def validate(batch):

    batch.validate(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="product_weight_g",
            min_value=0
        )
    )

    return True