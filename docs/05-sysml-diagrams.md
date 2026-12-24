# 05 – Diagram conventions: SysML views in Mermaid

> **Rule:** every diagram in this repository is a **SysML diagram**, drawn in **Mermaid** so that GitHub and VS Code render it with no extra tools.
>
> **Applies to:** `README.md`, `docs/`, `app/README.md`, `app/docs/`, `phone-app/`. Third-party skill files under `.agents/` are excluded. Project plans may use a Mermaid `gantt` chart, which is not a SysML view.

Mermaid does not know SysML. This page fixes how each SysML diagram kind is drawn with it, so all diagrams read the same way.

---

## 1. Diagram kinds

| SysML kind | Header | Use it for | Mermaid type |
|---|---|---|---|
| Block definition | `bdd` | What the blocks are: composition, generalization, value properties | `classDiagram` |
| Internal block | `ibd` | How the parts of one block connect: connectors, ports, item flows | `flowchart` |
| Package | `pkg` | Grouping and dependencies between packages, layers, repositories | `flowchart` with subgraphs |
| Activity | `act` | Procedures, decisions, build and data flows | `flowchart` |
| Sequence | `sd` | Messages between parts over time | `sequenceDiagram` |
| State machine | `stm` | States and transitions of one block | `stateDiagram-v2` |
| Requirement | `req` | Requirements and their derive, satisfy and verify relations | `requirementDiagram` |

SysML has no timeline, quadrant or mind-map diagram. Data like that goes in a **table**. Topic maps become a `pkg` diagram.

---

## 2. Frame header

Every diagram starts with a Mermaid front-matter title in the SysML frame format:

```text
<kind> [<model element type>] <model element name> [<diagram name>]
```

```text
---
title: "ibd [block] NRF52840_DK [Debug and console connections]"
---
flowchart LR
    ...
```

Model element types used here: `package`, `block`, `activity`, `interaction`, `state machine`, `model`.

---

## 3. Notation per kind

### bdd – `classDiagram`

| SysML | Mermaid |
|---|---|
| Block | `class Hub { <<block>> }` |
| Value property | `+flash : Bytes = 1 MB` line in the class body |
| Part property (composition) | `Hub *-- "1..16" ZoneNode : zones` |
| Reference (shared) | `Hub o-- Router : uplink` |
| Generalization | `Node <\|-- ZoneNode` |
| Dependency | `A ..> B : «use»` |

### ibd – `flowchart`

| SysML | Mermaid |
|---|---|
| Enclosing block (frame) | `subgraph DK["«block» NRF52840_DK"]` |
| Part | node `SOC["soc : nRF52840"]` (`name : Block`) |
| External part (outside the block) | node outside the subgraph |
| Connector | `A ---\|"swd : SWD"\| B` (undirected) |
| Item flow | `A -->\|"«flow» logs : Text"\| B` (arrow = flow direction) |
| Optional or conditional connector | dotted `A -. "label" .- B` / `A -.->\|"label"\| B` |

Mermaid cannot draw ports on a block's border. Port names go in the connector label as `port : Interface`.

### pkg – `flowchart` with subgraphs

| SysML | Mermaid |
|---|---|
| Package | `subgraph P["«package» Zephyr"]` |
| Element in a package | node inside the subgraph |
| Dependency | `A -.->\|"«use»"\| B`, `«import»`, `«include»` |

### act – `flowchart`

| SysML | Mermaid |
|---|---|
| Initial node | `I((" ")):::initial` |
| Activity final | `F(((" "))):::final` |
| Action | rounded node `A("Build image")` |
| Object node (data, file) | rectangle `O["zephyr.hex"]` |
| Decision / merge | diamond `D{"Builds?"}`; guards on the edges: `-->\|"[yes]"\|` |
| Control flow | `-->` |
| Object flow | `-->` from or to an object node |
| Partition (swimlane) | `subgraph L["«partition» Developer"]` |

End every `act` diagram with the two class definitions:

```text
classDef initial fill:#000,stroke:#000
classDef final fill:#000,stroke:#000
```

### sd – `sequenceDiagram`

| SysML | Mermaid |
|---|---|
| Lifeline | `participant M as main : Thread` (`role : Block`) |
| Human actor | `actor Dev as Developer` |
| Synchronous message | `->>` |
| Reply / asynchronous | `-->>` |
| Combined fragment | `alt`, `opt`, `loop`, `par` |

### stm – `stateDiagram-v2`

Transition labels follow SysML: `trigger [guard] / effect`.

### req – `requirementDiagram`

| SysML | Mermaid |
|---|---|
| Requirement | `requirement W { id: W ... }` (`functionalRequirement`, `performanceRequirement`, `interfaceRequirement` as needed) |
| Block, test case | `element hub { type: block }` |
| Relations | `- derives ->`, `- satisfies ->`, `- verifies ->`, `- refines ->`, `- traces ->`, `- contains ->` |

---

## 4. Checklist for a new diagram

- [ ] It is one of the kinds in § 1, and its header says which.
- [ ] Block, part and package names match the text and tables next to it.
- [ ] `act` diagrams have one initial node and at least one final node, and guards in `[brackets]`.
- [ ] It renders in the GitHub preview (or the VS Code Markdown preview with Mermaid support).
