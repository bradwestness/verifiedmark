# Verification evidence for foreign imports

Discussion draft for `verifiedmark-core/0.3` and `verifiedmark-report/0.3`.
[Artifact identity (#42)](https://github.com/bradwestness/verifiedmark/issues/42) ·
[Effective limits (#50)](https://github.com/bradwestness/verifiedmark/issues/50)

## Problem

Core §10.4 currently identifies a verified foreign spec by its content digest.
That identifies the contract text. The same text can be verified against a
different implementation or inherit a different arithmetic mode from a
directory manifest. A consumer must be able to tell which guarantee it is
using before it assumes a postcondition or executes foreign code.

## Proposed Core rules

- **Proof-only import.** A consumer can use the verified contract in proofs
  when trusted evidence matches the foreign spec bytes, Core version, profile,
  and effective policy. The producer's evidence binds the implementation and
  verification inputs it actually checked. The consumer can validate that
  evidence without having executable bytes available locally.
- **Executable import.** The consumer also validates the digest of the exact
  artifact it links or loads, and checks the profile mapping at the ABI boundary.
  Source identity alone cannot identify a compiled artifact. When an artifact
  is produced after source verification, evidence must establish its connection
  to the checked inputs. A link without that evidence fails at `dependencies`.
- **Policy compatibility.** The consumer checks capability attenuation and that
  the effective limits and boundary value mappings support the guarantees it
  wants to use. Arithmetic modes need an explicit compatibility rule. A proof
  under unbounded arithmetic cannot be treated as a bit-vector proof by applying
  a generic more-restrictive-than comparison. Cross-profile guarantees about
  string length or signed division likewise depend on their value mapping.
- **Report provenance.** Evidence comes from a producer trusted by the verifier
  configuration or orchestrator. A sidecar is a transport for that evidence. A
  matching hash and a syntactically valid passing report establish content
  identity. Producer identity comes from the configured trust path. Missing,
  ambiguous, stale, or incompatible evidence
  fails closed, as do cycles and dependencies that exceed the consumer's policy.

The existing `## Imports` syntax can serve both cases. The consumer already
knows whether it is verifying an abstract call boundary or resolving code for
execution. A profile supplies the artifact and ABI mapping. It inherits the
same evidence checks.

## Arithmetic compatibility case

A signed 64-bit function that returns `value + 1` has three different
outcomes at `9223372036854775807`. Bit-vector arithmetic wraps to the signed
minimum. Checked arithmetic must prove the call cannot overflow. Unbounded
arithmetic can produce a value outside the portable boundary. A matching spec
digest and an identical Wasm function signature do not establish that the
consumer can reuse the producer's postcondition.

Require the same arithmetic semantics by default. Allow a different mode only
when verified evidence demonstrates the imported contract under the consumer's
semantics over its admitted inputs, including intermediates and the return
value. A stricter capability ceiling may still use the existing subset check.
Keep ABI conversion rules in the profiles.

## Proposed report contract

Add one structured evidence record per verified subject in a new version of
the report schema. Let the existing verdict and diagnostics describe whether
verification passed. The evidence record identifies what that verdict covered.

| Record component | What it binds |
| --- | --- |
| Subject | Workspace-relative spec identity and digest, plus Core and profile versions |
| Effective policy | Resolved capabilities and limits, including defaults |
| Checked inputs | Implementation input digests and the manifests, dependencies, or build parameters that can change the verified guarantee |
| Executable artifact, when supported | Digest of the bytes to be linked and a profile-defined boundary mapping |
| Coverage | Whether the evidence is eligible for Core federation under the producer's declared coverage |

Define path identity and canonical digest inputs once in the report contract.
An aggregate report must select one matching subject and validate its digest,
eligibility, and verdict together. Current verifier-specific extension fields
can remain readable for diagnostics during migration. The new contract should
give consumers one way to determine whether evidence is eligible, including
how missing or partial coverage is handled.

## Evidence before adoption

The release audit now has a real producer and consumer for the current
extension format. Terrane separately verifies the native spec and emits the
import-free Wasm artifact. The trusted test orchestrator records the exact
Markdown and artifact digests. Portafilter proves the consumer contract
and executes the call with a full-width integer. It rejects an absent
receipt, changed spec bytes, and a replacement artifact of the same ABI.
[Shared federation fixture](https://github.com/bradwestness/verifiedmark/tree/main/conformance/execution/wasm-to-typescript)

Use paired producer and consumer fixtures across two independent verifiers.
Keep the spec bytes fixed in the negative cases so the fixtures distinguish
the proposed rule from the existing spec-digest check.

- Import a valid contract for proof and execute a valid, ABI-compatible artifact.
- Replace the executable bytes or change the mapping and require `dependencies`
  failure before execution. A proof-only consumer need not load the artifact.
- Prove a signed arithmetic boundary under one inherited overflow mode.
  Keep the spec and implementation fixed, change the ancestor manifest, and
  require fresh evidence. Keep a separate case that changes only the effective
  capability ceiling so an arithmetic compatibility rule cannot mask a
  confinement error.
- Reject evidence from an untrusted producer and evidence with a non-eligible,
  mismatched, or ambiguous child record.

Open questions for implementation review include the exact inventory needed
for generated or multi-artifact builds and how a consumer would verify
mode-refinement evidence. Core should define the guarantees. The report schema should
define their encoding. Signing, artifact generation, and cache policy can stay
with tools and orchestrators.
