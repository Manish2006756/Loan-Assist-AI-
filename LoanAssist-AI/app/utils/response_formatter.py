def serialize(schema, row):
    return schema.model_validate(row).model_dump(mode="json")
