---
title: "Anthropic says maintainers patched 21,337 scanner-reported issues in open source"
slug: ai-patched-open-source
date: 2026-12-24
description: "Anthropic says its free OSS Scanner sent 85,077 reports to 594 open-source projects, and maintainers patched 21,337 of them. I followed the work into public patch records to see what can be checked."
tags: [security, open-source, agents, investigation]
cover: img/cover.png
coverAlt: "Title card reading: Anthropic says maintainers patched 21,337 scanner-reported issues in open source. 594 projects enrolled, 85,077 reports sent, 4,378 high or critical findings patched. Anthropic OSS Scanner results, December 22, 2026."
---

![Title card reading: Anthropic says maintainers patched 21,337 scanner-reported issues in open source. 594 projects enrolled, 85,077 reports sent, 4,378 high or critical findings patched. Anthropic OSS Scanner results, December 22, 2026.](img/cover.png)

On December 12, the nvm project published a batch of security advisories. nvm is a tool many developers use to switch between versions of Node.js, the software that runs many web servers and developer tools. One advisory describes a way its installer could be tricked into cloning code from a folder on your own computer instead of from GitHub. Another describes a race — two things happening at the same moment — that could let an install skip its checksum, the fingerprint check that confirms a download is the real one. Both are marked high severity, and both list a fixed version: 0.42.0, released the same day.

Ten days later, Anthropic published the first results from OSS Scanner, a free tool it launched in October that uses its AI models to look for holes in open-source software. Open source means the code is public and anyone can read it, use it, and help maintain it. A hole, or vulnerability, is a flaw an attacker could use to do something the software was not supposed to allow. A maintainer is the person, often a volunteer, who reviews changes and decides what gets merged. A patch is the fix.

Anthropic's numbers are large. This post follows them in two directions: what Anthropic reports, in its own figures, and what a reader can check in public records, like the nvm advisories above. Those advisories also name who reported the holes: the reporter credit reads "oss-scanner". That makes part of Anthropic's ledger checkable in public records, and this post separates what can be checked that way from what rests on Anthropic's own tracking.

# What Anthropic reports

OSS Scanner is free and opt-in: a project signs up, and the scanner sends its maintainers batches of reports. Each report describes a suspected hole, usually with a suggested patch written by Claude, Anthropic's model. Anthropic says 594 projects enrolled after the October launch. As of December 15, the scanner had sent 85,077 reports, and maintainers had patched 21,337 of them, which is 25 percent.

Of those reports, Anthropic rated 12,253 as high or critical severity, about 14 percent of the total. Maintainers patched 4,378 of those, or 36 percent. The median time to fix — the middle value, so half were faster and half slower — was 6.6 days overall and 4.7 days for high and critical findings.

![Bar chart titled reports sent and patched. All reports: 85,077 sent, 21,337 patched. High or critical: 12,253 sent, 4,378 patched. Source: Anthropic, December 22, 2026.](img/reports.png)

:::describe
Two pairs of bars. All reports: 85,077 sent and 21,337 patched, 25 percent. High or critical severity: 12,253 sent and 4,378 patched, 36 percent. Figures are Anthropic's, as of December 15, 2026.
:::

For comparison, Anthropic describes its earlier manual programme. Between April and early October, it shared 1,338 vulnerabilities that human reviewers had validated one by one, and maintainers patched at least 496. Anthropic says that within two weeks of the scanner's first reports on October 15, maintainers had patched as many high and critical holes as in the preceding six months of that manual reporting. The patch rate for serious findings, it says, is now about 35 percent across the scanner and the manual programme combined, similar to before, but across far more reports. It also notes a caveat in its own text: projects that opt in to reports may be more likely to act on them, so the rate may partly reflect who signed up.

# How accurate are the reports

Report accuracy matters because checking a report costs maintainers time, so Anthropic asked the external experts who vet its manual disclosures to review samples of scanner findings. In early December, those reviewers judged that 99 of 100 sampled high and critical findings met the bar for a real vulnerability that was not already public. For medium findings it was 46 of 49, and for low findings 39 of 51. The rest, Anthropic says, were mostly ordinary bugs or suggestions with too little security impact to count as holes.

Severity ratings matched less often. The scanner's rating matched the external reviewers' rating for 78 percent of 186 confirmed findings, and when they differed, the rating was usually one level off. Anthropic says severity comes up consistently in maintainer feedback, and the most common complaint it reports is ratings higher than a project's own view of its risks supported. Some maintainers also found reports too long, or the first batch too large for a small volunteer team.

![Bar chart titled how sampled findings held up. High or critical: 99 of 100 met the bar. Medium: 46 of 49. Low: 39 of 51. Source: Anthropic, December 22, 2026.](img/accuracy.png)

:::describe
Three bars showing the share of sampled findings that met external reviewers' bar for a vulnerability report: high or critical 99 of 100, medium 46 of 49 (94 percent), low 39 of 51 (76 percent). Source: Anthropic's December 22, 2026 report.
:::

Most reports arrive with a suggested fix. Anthropic says 71,199 of the 85,077 reports, 84 percent, came with at least one patch that a second AI agent had vetted. Among merged patches, maintainers used the suggested patch as-is 17 percent of the time, made slight changes in 49 percent of cases, and overhauled it or wrote their own in 34 percent. Anthropic also tracked whether merged patches were later rolled back: 0.2 percent for unchanged Claude patches within 14 days, compared with 2.3 percent for maintainer-written ones, while noting maintainer patches tend to be larger and may address trickier bugs. These are Anthropic's measurements of its own programme, and the report names several ways they could be skewed.

The programme is not free to run. Anthropic estimates it spent $8.7 million in API usage over about two months, covered by its own fund, which works out to about $79 per report, or $550 per high or critical finding. Projects do not pay.

# Following the work into public records

Anthropic quotes four maintainers by name: Ulises Gascón of Express and Lodash, Jordan Harband of nvm, Stéphane Graber of Incus, and Andreas Dilger of Lustre. Gascón is quoted saying that across roughly 120 reports he did not find a single invented vulnerability. Harband is quoted saying dozens of findings were all valid, though not all as severe as indicated and not all necessarily vulnerabilities. Graber is quoted saying most other security issues reported to Incus now turn out to be duplicates of ones the scanner already found.

I checked the public advisory records for nvm. On December 12 it published ten security advisories, and eight of them credit "oss-scanner" as a reporter. The table below lists those eight, and the attached file, [verified-patches.csv](verified-patches.csv), has the same rows with links, severities, and fixed versions.

| Project | Hole, in plain words | Severity | Fixed in |
| --- | --- | --- | --- |
| nvm | Installer could clone code from a local folder posing as the GitHub address | High | 0.42.0 |
| nvm | A race could let an install skip its checksum fingerprint check | High | 0.42.0 |
| nvm | A project's settings file could get commands run through the debug command | High | 0.42.0 |
| nvm | A shortcut-link check could leak one-line files to other users on the same machine | Medium | 0.42.0 |
| nvm | A shortcut-link race could let another local user overwrite files | Medium | 0.42.0 |
| nvm | Download credentials in a mirror address could leak to other local users | Medium | 0.42.0 |
| nvm | Content behind a shortcut link could leak to other local users | Medium | 0.42.0 |
| nvm | A crafted version name could run a project's own copy of a tool | Low | 0.42.0 |

Readers can open each advisory and see the credit, the severity, and the fixed version for themselves. One of the eight, the shortcut-link check, is co-credited to other reporters as well.

Not every project record works this way. Incus, whose maintainer Stéphane Graber Anthropic quotes, published 23 advisories on December 18, and none of them credit oss-scanner; they credit others. That does not contradict Graber's quote, since reports can also arrive privately, but it means the public record confirms the scanner's role in some projects and is silent in others. Anthropic's overall total of 21,337 patched issues rests on its own tracking across all 594 projects, which readers cannot audit in full from public records alone.

The public record also shows the other end of the pipeline. In the OpenInference project, 57 public OSS Scanner issues were opened on December 15, 54 of them titled "OSS Scanner findings" and three titled by their finding, listing security findings and bugs for maintainers to work through, and they were still open when I checked. That matches Anthropic's own arithmetic: 25 percent patched also means most reports were not yet patched as of December 15, and Anthropic says it may pause a project's scans until most of what it sent has been addressed.

# What changed this week

Alongside the results, Anthropic announced changes based on maintainer feedback. Projects on GitHub can now opt in to receiving findings as individual private GitHub Security Advisories, the same format as the nvm records above. Projects can set a minimum severity so lower-rated findings are not sent. Maintainers can supply guidelines for how reports and patches should be written. Anthropic also says it has started notifying enrolled projects about major issues in their dependencies — the other open-source packages a project builds on — and that it now tells maintainers when a scan finds nothing, with the caveat that a clean scan does not mean a project has no holes.

The scanner itself is also finding more. Anthropic says that tested against the same collection of codebases, the original version returned 369 findings, November's 584, and December's 734, with about 11 percent variation between repeated runs of the same version.

# What to take from it

The arrangement Anthropic describes is a loop: an AI reads public code, writes up suspected holes with suggested fixes, and the people who maintain that code decide what to merge. Anthropic's figures say maintainers patched 21,337 scanner-reported issues in about two months across 594 projects, including 4,378 it rated high or critical, with a median fix time under a week for serious findings. External reviewers sampled the serious findings and judged nearly all of them real. Maintainers quoted in the report describe the findings as valid, with severity ratings and batch size as the recurring complaints.

Part of the ledger is public and part is not. Some advisories, like nvm's December 12 batch, credit oss-scanner as reporter and list fixed versions anyone can open. Other projects' advisories credit other reporters or keep details private, and the overall totals are Anthropic's own tracking. The public parts — credited advisories, open scanner issues waiting on maintainers, and the quoted feedback — sit alongside Anthropic's reported figures. As more findings arrive through public advisory formats, more of the ledger should become checkable by anyone.

# Sources

- Anthropic, [OSS Scanner: Early results and updates](https://www.anthropic.com/research/oss-scanner-dec-2026), December 22, 2026. All programme figures, accuracy samples, patch-quality measurements, costs, and maintainer quotes are from this report.
- nvm security advisories, published December 12, 2026: [GHSA-m832-vhw2-3vrr](https://github.com/nvm-sh/nvm/security/advisories/GHSA-m832-vhw2-3vrr), [GHSA-54hj-mm25-7846](https://github.com/nvm-sh/nvm/security/advisories/GHSA-54hj-mm25-7846), [GHSA-4gjg-3xjc-m52h](https://github.com/nvm-sh/nvm/security/advisories/GHSA-4gjg-3xjc-m52h), [GHSA-7p3v-c8p3-8hrg](https://github.com/nvm-sh/nvm/security/advisories/GHSA-7p3v-c8p3-8hrg).
- The other four nvm advisories in the table: [GHSA-83hj-r592-2m54](https://github.com/nvm-sh/nvm/security/advisories/GHSA-83hj-r592-2m54), [GHSA-xqcr-pjjq-g5f8](https://github.com/nvm-sh/nvm/security/advisories/GHSA-xqcr-pjjq-g5f8), [GHSA-3jh4-6rc3-788f](https://github.com/nvm-sh/nvm/security/advisories/GHSA-3jh4-6rc3-788f), [GHSA-mfq9-j5pg-74fg](https://github.com/nvm-sh/nvm/security/advisories/GHSA-mfq9-j5pg-74fg).
- OpenInference, [OSS Scanner findings issues](https://github.com/Arize-ai/openinference/issues/4758), opened December 15, 2026.
- Download: [verified-patches.csv](verified-patches.csv), the eight advisories in the table with severity, fixed version, and links. Each advisory credits oss-scanner as reporter; the file records the credit in its attribution column.
