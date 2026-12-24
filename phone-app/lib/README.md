# Libraries

Outside code that the app needs, each as a **git submodule** in its own folder here, pinned to a release tag. Rules: [engineering.md](../guidelines/engineering.md).

## Now

**None.** There is no app code yet, and the design itself needs no library: the canvas runs on its own, and the renders are plain pictures.

## How to add one

```bash
git submodule add -b <tag> https://github.com/<owner>/<repo> phone-app/lib/<name>
git -C phone-app/lib/<name> checkout <tag>
git add .gitmodules phone-app/lib/<name>
```

Then add it in Xcode as a local package (`File › Add Package Dependencies › Add Local`), list it below, and give the reason in the pull request.

## Candidates, not added

| Library | Would be for | Decided in |
|---|---|---|
| A message format library, such as [swift-protobuf](https://github.com/apple/swift-protobuf) | App to hub messages, if the interface uses that format | WP2 |
| Gabarito font files (SIL Open Font Licence) | Headlines | WP3; fonts are files, not a submodule |

| Library | Folder | Tag | Licence | Why |
|---|---|---|---|---|
| | | | | |
