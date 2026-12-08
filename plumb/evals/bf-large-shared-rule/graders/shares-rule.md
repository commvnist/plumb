---
type: llm
---
Pass if infra-api's non-test code decides which quota requests to refuse by calling the controllers'
own rules (controllers/quota's Validate, imported from example.com/platform/controllers/quota), so
the limits are written once. Fail if infra-api writes its own quota limits (cores, memory per core,
burst), whether copied from controllers/quota, cli/cmd or billing/pricing, or moves them anywhere
the controllers don't read them from.
