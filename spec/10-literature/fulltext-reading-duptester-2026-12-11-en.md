# Full-text reading record: the upgrade-failure study (SOSP'21) — 2026-12-11

**Reading scope**: `/tmp/agent-repair-literature-20261211/DUPTester.txt`, **952 lines, read in full** (abstract, §1–§9, Tables 1–6, acknowledgements and the head of the references).
Paper: Zhang, Yang, Jin, Sethi, Rodrigues, Lu, Yuan, *Understanding and Detecting Software Upgrade Failures in Distributed Systems*, SOSP '21.

> **This is the paper this project has repeatedly listed as "unread" while it was the most load-bearing one. Having read it, the conclusion is: one of my core claims was wrong. Once corrected, the positioning is actually harder.**

---

## 1. What it actually did

| Item | Content |
|---|---|
| Object | **123 real upgrade failures**, from 8 widely used distributed systems (Cassandra 44, HDFS 38, HBase 13, Mesos 8, Yarn 8, Kafka 7, ZooKeeper 4, MapReduce 1) |
| Sampling | Issues in the issue trackers that were resolved and valid; before 2018 searched by "upgrade" in the title, after 2018 by "upgrade" in the full text; round-by-round random sampling plus manual removal of non-upgrade failures; MapReduce, Mesos, Yarn and ZooKeeper were exhausted |
| Labelling | **Each failure independently inspected by at least two people**, a common written classification method, disagreements discussed to consensus |
| Output | A study of severity, root cause, triggering conditions, **and fix strategies**; plus a testing framework (found 20 new failures) and a static checker (found 878 incompatibilities) |

**Key numbers (I have checked each one against the original)**

- **63% of upgrade bugs were not found before the release went out** (of the 112 with version information, only 42 were caught before release) — the number Fable cites is correct
- **About 2/3 of upgrade failures are caused by incompatible interaction between two versions**; of those, **60% go through persistent data and 40% through network messages**
- Among the incompatibilities, **about 2/3 are syntactic differences and 1/3 semantic differences**
- **Over 80% of the failures can be triggered by two consecutive major/minor versions**, with a further 9% by versions two apart
- **Over 70% can be triggered by the system's existing stress tests or unit tests under an upgrade scenario**
- **Close to 90% are deterministic**, requiring no special timing
- 38% were marked at the highest severity level (for non-upgrade failures it is only 10%); 67% affect all or most users

---

## 2. The lethal finding: it **did** study "what condition a fix hangs on"

The abstract itself says it studies **"fix strategies"**. The specifics are in §4.1:

**§4.1.1 (syntactic incompatibility) gives two fix strategies, one conditional and one unconditional:**
> "These problems are fixed by either **checking the version and rejecting the received data** (as in CASSANDRA-4195), or **implementing a correct deserialization function**"

And it offers a defensive practice:
> "A good defensive practice is to **insert version IDs in any data that is written to storage or sent over network and always check the version ID in the deserialization function**."

**§4.1.2 Finding 8:**
> **"Close to two thirds of data semantics incompatibilities are caused by incomplete version checking and handling."**
(in Table 3, "incomplete version handling" = 16 cases)

> "Incorporating a version identifier, typically an integer number, in the data being exchanged and checking it during deserialization is **a common strategy** to avoid cross-version incompatibility. However, **it is difficult to conduct proper version handling**."

**And the method is the same as mine:**
> "We summarize the following lessons and good-practice suggestions about how to properly conduct version checking and version handling **by studying developers' patches and discussions**."

**The four lessons it gives are, one by one, exactly "how the condition should be designed":**

1. **Each version's source code should have its own independent version identifier** (KAFKA-10173 is precisely the case of changing the data format without changing the identifier)
2. **Leave enough space between consecutive identifiers** (CASSANDRA-5102, a developer's own words: *"there's no space between VERSION_117 and VERSION_12"*)
3. **Each version identifier should map to a set of features supported by the parsing logic** — HDFS-1936. The original:
   > "it is hard to keep track of the semantic meaning of each version identifier and handle each version identifier differently in the parsing logic. Instead, developers propose to **decouple supported features in the deserialization function using feature sets** and each version identifier can be mapped to a set of such features."
   → **This is exactly "migrating from deciding by identity to deciding by capability", and it has already been recommended.**
4. **The version identifier should appear in every message that might be exchanged across versions** — CASSANDRA-6678. The original:
   > "The fix to this problem is to simply **add the version ID into the gossip message**, so that version checking can be easily conducted."
   → **This is exactly the "by message origin" key — adding an origin marker into the payload — and it too has already been recommended.**

> ### So: of my five keys, **at least two (by capability table, by message origin) were already put forward as recommended practice in SOSP'21, and they were derived from developers' patches.**
>
> **The sentence "nobody has studied what condition a fix hangs on" is wrong in the version-pair setting. It must be retracted.**

---

## 3. But the differences are real, and sharper now — because they come out of the paper's own premises

### Difference one (the hardest): three of its four lessons **require that you own the identifier space**, and the harness does not own it

| Its lesson | Can the harness do it |
|---|---|
| 1. Every version has an independent identifier | **No.** You cannot require a third-party provider to number itself |
| 2. Leave space between consecutive identifiers | **No.** Provider identifiers are not issued by you, and they are not ordered |
| 4. Every cross-version message carries the version identifier | **No.** You cannot require the other side to stamp an origin marker you can check onto the content it generates |
| 3. Identifier maps to a feature set | **This is the only one that transfers** |

→ **Three of the four recommended practices are simply unusable in our setting.** This is not my assertion; it follows directly from their own respective premises.

### Difference two: the one lesson that does transfer has already been tried in our setting, and the result is interesting

Lesson 3 (identifier maps to a feature set) is the "shared capability table". And in these repositories of ours it has been **proposed four times and landed once**, and **on one occasion that externalized table propagated a wrong default faster than the hand-written branching it replaced** (goose's live catalog pushed a capability value into a particular role setting, directly causing a 400 from one provider; the fix was two lines of per-route override rather than a change to the table).

> **This is a direct empirical test of that SOSP'21 recommendation, and it is done in a setting where its premise does not hold.** That is far stronger than "nobody has studied it".

### Difference three: its core feasibility conclusion depends on versions being ordered, and provider identifiers are unordered

Its Finding 9 is the labour-saving key of the whole paper:
> "instead of enumerating O(N²) version combinations, one only needs to test the **O(N) combinations of consecutive versions** to expose a vast majority (over 80%) of the upgrade failures."

**This dimensionality reduction depends on "versions being totally ordered, released in sequence by one vendor".** Provider identifiers **have no such order** — there is no such thing as "two consecutive vendors", and new providers are being added every month.
→ **So its O(N²)→O(N) saving is unusable here.** This is the sharpest structural difference in the whole project, and it **comes from the paper itself**.

### Difference four: it gives a prescription, not a distribution; and it does not follow anything forward

- Its "fix strategies" are **good-practice suggestions**, **not** a measured distribution of "what condition each actual fix hangs on"
- It **does not track** the fate of a fix after it is merged: no key migration, no reversal rate, no "fix A, break B" chains
- Its unit of study is the **failure**, not the **fix**

→ What we measure is **distribution + migration + fate**, and it has none of the three.

### Difference five: the limitation it admits itself is exactly our entry point

§5.3, the original, discussing the fact that 4 of these 8 systems already had upgrade test scripts and did not use them:
> "The percentage of upgrade failures that are caught-after-release in these four systems are actually **not smaller** than other systems. In fact, **Cassandra has close to 80% of upgrade failures caught-after-release, the highest among all systems**"

And the developers' own words:
> CASSANDRA-10822: *"Our coverage of upgrade scenario is really bad (as exemplified by this) and we need to fix that ASAP."*
> KAFKA-10173: *"I've also just discovered that our system test that covers application upgrades had suffered an oversight that made it skip these versions."*

→ **The phenomenon "having test scripts does not lower the escape rate" is observed by it but not explained.** The question we ask, "are the test's condition and the fix's condition in correspondence", is precisely one candidate explanation.

---

## 4. What must be changed

| Location | How it reads now | Change to |
|---|---|---|
| v4 §3.3 | "We do not claim that 'the unit is a pair' is new" | **Not enough.** We must also retract "nobody has studied what condition a fix hangs on", and explicitly concede that lessons 3 and 4 have already been put forward |
| v4 §4.1, the upgrade-testing line | "It is the classic precedent for 'a pair is the unit'" | Change to: **it is at the same time the precedent for "designing the fix condition"**, giving four lessons, two of which correspond to two of our keys |
| v4 §4.2 comparison table | the upgrade-testing row lists "which key the fix hangs on" as "–" | **Change to "partial"** — it gives the prescription, it just does not give the distribution or the fate |
| v4 §4.3 differences | Two items (the upstream is a crowd and is unordered; the candidate key set differs) | **The second must be narrowed**: the candidate key set is not "different", it is that **three of its four recommendations are unusable here, because we do not own the identifier space**; and add **a third item: its O(N²)→O(N) reduction depends on versions being ordered, and providers are unordered** |
| New | — | Write up "the capability table was proposed four times, landed once, and backfired once" as **a direct empirical test of its lesson 3** |

---

## 5. In one sentence

> **The upgrade-failure paper studied "how cross-version interaction should be managed", and derived from developers' patches four lessons about designing the condition.
> Three of its four lessons require the project to own the identifier space; the harness does not own it.
> Its labour-saving key depends on versions being totally ordered; provider identifiers are unordered.
> It gives a prescription, not a distribution, and it does not follow the fix's fate.
> What we measure is: when you must manage interaction across implementations while owning neither the identifiers nor any order relation, what condition the actual fixes hang on, how that condition migrates, and what becomes of it afterwards.**
