# 0003 – Shared domain types live in `app/shared`

- **Status:** Accepted
- **Date:** 2026-11-17

## Context

`Importance` (`must` / `nice`) was defined in `app/modules/tailoring/scoring.py`. The new `offers`
module stores the importance of each offer requirement, so its model needed the same enum. Importing
it from `tailoring` would make `offers` depend on `tailoring`, while `tailoring` will soon load
`Offer` from `offers` to tailor a CV to a saved offer. Two modules importing from each other risk a
circular import (`ImportError: ... partially initialized module`) and hide which module owns what.

`Importance` is needed by both modules independently: `tailoring` uses it for requirements typed into
`POST /tailoring/preview` with no saved offer, and `offers` uses it for saved requirements. Removing
either module would not remove the need for the concept.

## Decision

- `app/shared/` holds **domain concepts that several modules need independently of each other** –
  removing one of those modules would not remove the need for the concept. `Importance` is the first.
- `app/core/` stays the place for **technical infrastructure**: database session, error handling,
  base models and schemas.
- A concept with one owning module stays in that module, even if others import it. `SkillCategory`
  describes a skill, so it stays in `app/modules/skills/enums.py`.
- `app/shared/` **never imports from `app/modules/`**. Dependencies point one way only:
  `app/modules/* -> app/shared`, which makes import cycles through `shared` impossible.

## Alternatives considered

- **Keep `Importance` in `tailoring`.** `offers` would import from `tailoring` and `tailoring` from
  `offers`: a circular dependency.
- **Move it to its owner, `offers/enums.py`.** No cycle, and consistent with `SkillCategory`, but
  `tailoring` would import from `offers` even for requirements that have nothing to do with a saved
  offer. The concept does not belong to offers alone.
- **Put it in `app/core/`.** Mixes business concepts into the technical infrastructure package.

## Consequences

- One definition of `Importance`; `offers` and `tailoring` import it from `app.shared.enums`.
- Before adding anything to `app/shared/`, ask: does it have a single owning module? If yes, it
  belongs there instead. This keeps `shared` from becoming a catch-all folder.
- Moving a class between modules does not change the database: the enum column type is named after
  the class (`importance`), which is unchanged.
