# Naming Conventions

## Goal

Names in the framework should explain structure, not business meaning.

## Recommended patterns

### Variables

Prefer:

- `input_frame`
- `output_frame`
- `dataset_catalog`
- `stage_execution_metrics`
- `generated_artifact_paths`
- `group_by_columns`
- `aggregation_map`

Avoid vague names such as:

- `df`
- `tmp`
- `ret`
- `obj`
- `data2`

Those names are sometimes fine inside tiny scopes, but they make framework code
harder to teach and harder to extend.

### Stage names

Use action-oriented names:

- `customer_projection`
- `balance_filter`
- `feature_join`
- `final_schema`

### Dataset names

Use role-oriented names:

- `customer_base`
- `current_balances`
- `joined_features`
- `final_features`

Avoid names tied to internal table IDs or vendor system labels.

## Rule of thumb

If a new engineer can predict what a variable contains just from its name, the
naming is probably strong enough.
