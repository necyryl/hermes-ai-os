# Ukrainian Localisation Hermes Agents

Ukrainian localisation package for Hermes / Multitasker agent surfaces.

This package contains the Ukrainian static-message catalog for the Hermes CLI /
gateway layer and the Ukrainian translation module for the Hermes web UI. It is
intended for installations that already have Hermes / Multitasker source files
and want to add or restore Ukrainian-language UI and agent messages.

## Contents

- `locales/uk.yaml` - Ukrainian YAML catalog for Hermes static user-facing
  messages, slash-command replies, approval prompts, gateway status text, and
  agent/session messages.
- `web/src/i18n/uk.ts` - Ukrainian TypeScript translation module for the Hermes
  web UI, including navigation, sessions, analytics, models, logs, cron,
  profiles, plugins, skills, configuration, achievements, and Kanban text.

## Install

From the root of your Hermes / Multitasker checkout:

```bash
cp ukrainian-localisation-hermes-agents/locales/uk.yaml locales/uk.yaml
cp ukrainian-localisation-hermes-agents/web/src/i18n/uk.ts web/src/i18n/uk.ts
```

If your checkout does not already register Ukrainian, make sure the app has:

- `uk` in the supported language list for the Python i18n layer.
- `uk` in the web UI `Locale` union.
- `import { uk } from "./uk";` in the web UI i18n context.
- `uk` in the web UI translation map.
- Ukrainian display metadata, for example `uk: { name: "Українська" }`.

The source Multitasker tree this package was taken from already includes those
registrations.

## Enable Ukrainian

For CLI / gateway messages, set one of:

```bash
HERMES_LANGUAGE=uk
```

or add this to `config.yaml`:

```yaml
display:
  language: uk
```

For the web UI, choose `Українська` in the language switcher after the `uk.ts`
module is registered and the frontend is rebuilt.

## Verify

After installing, run the checks normally used by your Hermes / Multitasker
checkout. At minimum:

```bash
python - <<'PY'
from agent.i18n import t
print(t("gateway.no_active_goal", lang="uk"))
PY
```

For the web UI, run the project's TypeScript or frontend build command and open
the language switcher to confirm that `Українська` appears.

## Name

Canonical name: **Ukrainian Localisation Hermes Agents**.

Repository-friendly slug: `ukrainian-localisation-hermes-agents`.

## Source

Copied from the Ukrainian localisation files in `necyryl/multitasker`.
