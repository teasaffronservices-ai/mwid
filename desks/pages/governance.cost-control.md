<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# governance.cost-control

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Token and API spend per agent vs budget

Records needed:

- model_costs: date, desk, model, tokens_in, tokens_out, cost, budget

Steps:

1. Read real use from the provider
2. Let code compare it with the budget
3. Find long inputs and repeated runs
4. Stop at the limit and tell the founder

Result columns: desk, action, reason

## Route each job to the cheapest model that passes its test

Records needed:

- model_tests: model, desk, passed, total, cost_per_job

Steps:

1. Test each model on that desk's cases
2. Let code pick the cheapest that passes all
3. Test again after any model change
4. Keep a person where none passes

Result columns: desk, model, reason

## Monthly cost report and savings found

Records needed:

- model_costs: date, desk, model, tokens_in, tokens_out, cost, budget

Steps:

1. Compare with last month and work done
2. Use code in place of a model where the answer is fixed
3. Test quality before and after
4. Report only savings that were measured

Result columns: saving, amount, quality_same, proof
