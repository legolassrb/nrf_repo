---
name: version
description: Versioning for this repo: commit messages, CHANGELOG.md, release notes, version bumps and tags. Use when committing, splitting changes into commits, writing a changelog or release notes, bumping app/VERSION, or tagging a release.
---

# Version

You own this repository's **history as a record**. Commit messages are written so that the changelog and release notes can be derived from them without opening the diff. Every message, changelog entry and tag follows [FORMAT.md](FORMAT.md), the single source of truth for formats. Branch, tag and merge rules live in the [README → Versioning guidelines](../../../README.md#versioning-guidelines).

Scope: git history, `CHANGELOG.md`, release notes, `app/VERSION` and tags. Source code, tests and the content of docs belong to other work. Verification belongs to the user (the `nrf-develop` gate, [docs/04](../../../docs/04-verification.md)).

Pick the mode from the request: **commit**, **changelog**, **release notes** or **release**.

## Commit

1. Inspect `git status --short`, `git diff`, `git diff --staged`, `git submodule status` and `git log -15 --format='%h %s'`.
2. Hold back what must stay out of history: `build/`, anything under `ncs/` except an intended submodule pointer bump, secrets, `.env`, local overrides and `.DS_Store`. Report each item and why. The `ncs/nrf` pointer goes only in a `build(ncs)` commit on a `build/ncs-*` branch.
3. Plan the commits. One logical change per commit, each leaving the tree buildable, ordered so dependencies come first. Show the plan as `type(scope): summary` + files.
4. Write each message to [FORMAT.md → Commit message](FORMAT.md#commit-message): a header that reads as a changelog line, a body with **why**, **what** and **impact**, and the footers that apply.
5. Stage explicit paths only and commit with a heredoc message. Then show `git log --stat -n <count>`.

**Done when** every planned commit exists, `git status` shows only what you held back (each reported), and every header passes the header rules in FORMAT.md.

Commits stay on the current feature branch. Before committing on `main`, stop and ask. History that has been pushed is permanent: correct it with a new commit, not an amend or a rebase.

## Changelog

1. Range: from the latest tag `git describe --tags --abbrev=0 --match 'v*'` to `HEAD`. With no tags, use the whole history.
2. Read the **full** messages: `git log <range> --no-merges --format='%h%x09%s%n%b%x1e'`.
3. Map each commit to a section with [FORMAT.md → Changelog mapping](FORMAT.md#changelog-mapping). Rewrite each entry for a reader of the firmware, using the body's **what** and **impact**. Keep the short hash.
4. Update the `## [Unreleased]` section of `CHANGELOG.md` (create the file from the template if it is missing). Merge the new entries with what is already there, without duplicating hashes.

**Done when** every commit in the range is either in a section or deliberately omitted under the mapping rules, and you can name the omitted ones if asked.

## Release notes

Input: a tag or a range (default: the latest tag to `HEAD`).

1. Build the changelog entries for the range (steps 1–3 above).
2. Gather facts the commits do not carry: the SDK pin (`git -C ncs/nrf describe --tags`), the toolchain version, FLASH/RAM per preset (from the user's V3 record or a fresh build), and the verification record (V1–V7, who approved and when). **Ask the user for anything missing.** Leave a field empty rather than guess it.
3. Fill [FORMAT.md → Release notes](FORMAT.md#release-notes). Return the text, or write it where the user asks (merge request, `gh release create --draft`).

**Done when** every template field is filled from evidence or explicitly marked `TBD (needs <who/what>)`.

## Release

A release is a merge request plus a tag. Each step that touches `main` or the remote waits for the user.

1. **Preconditions:** you are on `main`, the tree is clean and up to date with `origin/main`, and the user has approved **V1–V7** on this commit. If any of these is not met, stop and report it.
2. **Choose the version.** Read the commits since the last tag and apply [FORMAT.md → Version bump](FORMAT.md#version-bump). State the bump and the commits that drive it. Use the user's version if they gave one, after checking it is a valid increase and not an existing tag.
3. **Release branch** `chore/release-vX.Y.Z`:
   - set `app/VERSION` (FORMAT.md shows the field mapping, including `-rcN`);
   - move `[Unreleased]` into `## [X.Y.Z] - YYYY-MM-DD` in `CHANGELOG.md` and update the compare links;
   - commit `chore(release): vX.Y.Z`.
4. **Hand over:** the release notes draft plus the merge request checklist (README). The user verifies and merges.
5. **Tag**, after the user confirms the merge:
   - check that `app/VERSION` on the merge commit renders exactly the tag's version (tag = `v` + the boot-log version);
   - create the annotated tag with [FORMAT.md → Tag message](FORMAT.md#tag-message) and show it with `git show vX.Y.Z --stat`.
6. **Publish** (`git push origin vX.Y.Z`, a GitHub release) only when the user says so.

**Done when** the tag exists on the verified merge commit, its version matches `app/VERSION`, and the user has the release notes.

Tags are permanent: a wrong release gets a new PATCH, and existing tags are never moved or deleted.
