# Phone app guidelines

Rules for every new screen and, later, for the app code. The [`nrf-app` agent](../../.claude/agents/nrf-app.md) follows all of them; so does anyone who designs or builds the app.

| File | Holds | State |
|---|---|---|
| [product-rules.md](product-rules.md) | What the app may promise and do. Comes from the requirements and the owner's decisions | Agreed, some rules proposed |
| [ios-platform.md](ios-platform.md) | Apple's Human Interface Guidelines as they apply here: navigation, sizes, accessibility, notifications | Agreed |
| [look.md](look.md) | Colours, type, the parts we draw ourselves, spacing | Agreed |
| [words.md](words.md) | How the app talks: voice, words, languages | Agreed |
| [engineering.md](engineering.md) | Code, libraries, tests, versioning, for when coding starts | **Proposed**, needs the owner's yes |

When a guideline and a requirement in [docs/06](../../docs/06-smart-irrigation-hub-requirements.md) to [09](../../docs/09-smart-irrigation-hub-requirements-review.md) disagree, the requirement wins until the owner changes one of them.

## How to check a new screen

- [ ] It traces to a requirement or a decision in [design.md](../design/design.md).
- [ ] It follows each file above, in light and dark, and at large text.
- [ ] Every fault it can show has a next step for the user.
- [ ] It looks like it belongs to the [existing screens](../design/README.md).
