# MWID: My Work Is Done

**MWID (My Work Is Done) by Tea Saffron Services** is an open-source AI workflow framework for solo founders. It provides business playbooks, approval controls, and an audit trail for work across sales, marketing, operations, finance, and compliance.

**Status:** Early preview. Follow implementation and pilot progress on the [build board](BUILD_BOARD.md).

## Try MWID

- **Coding agents:** Clone or download the repository, open the folder in your agent, and ask it to read [START_HERE.md](START_HERE.md). The guide covers onboarding and runtime setup.
- **Chat assistants:** Run `python tools/bundle.py` from the extracted repository, then attach the generated `dist/MWID_CORE.md` to your chat. The GitHub source ZIP ships the bundle generator.
- **Explore without setup:** Browse the [organisation chart](org/chart.yaml), [playbooks](playbooks/), and [approval rules](governance/permissions.yaml).

## Example workflow: review stock and sales for a small business

Ask your AI to review inventory for a sample chai business using the [Operations playbooks](playbooks/operations/). Give it a sample stock count and a pending order. Ask it to identify a stock shortfall, show which records support its conclusion, and draft the next action for your approval. This gives solo founders a concrete way to evaluate an AI workflow before connecting business data.

## Common questions

**Who is MWID for?** Solo founders who want an AI assistant to follow repeatable business workflows and surface decisions for approval.

**What can MWID do?** It routes requests to specialised desks, prepares drafts and briefs, and records actions. Its playbooks cover topics such as customer support, inventory, cash flow, GST, and sales.

**Does MWID need a specific AI provider?** The startup guide describes conversation, coding agent, and scheduled modes. Scheduled execution requires Python dependencies and a configured model.

**Can it act on my behalf?** Founder approval is required for actions such as payments, signing, deletion, and public posting. See the [agent instructions](AGENTS.md) and [security rules](governance/security.md).

**Where can I follow updates?** Watch the [GitHub repository](https://github.com/teasaffronservices-ai/mwid) or read the [changelog](CHANGELOG.md).

Built by Faiz Mullani. Organisation design adapted from Paperclip (MIT). Licence: MIT.
