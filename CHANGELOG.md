# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [8.0.0](https://github.com/Constantin-Hentgen/Bob/compare/v7.0.0...v8.0.0) (2026-12-07)


### ⚠ BREAKING CHANGES

* /shopping, /list and /recipes are removed, and Bob no longer talks to Emile. Delete the emile service data and the EMILE_* variables from the stack.

### Added

* fully decouple food management from Bob ([#95](https://github.com/Constantin-Hentgen/Bob/issues/95)) ([a010a00](https://github.com/Constantin-Hentgen/Bob/commit/a010a00fce2889bad3a3ac89786749a214d694ce))
* start running loops from a shared location ([#98](https://github.com/Constantin-Hentgen/Bob/issues/98)) ([a6901e1](https://github.com/Constantin-Hentgen/Bob/commit/a6901e163ffeb2e818b7d3a1decbed4823ddb8fe))

## [7.0.0](https://github.com/Constantin-Hentgen/Bob/compare/v6.0.0...v7.0.0) (2026-11-22)


### ⚠ BREAKING CHANGES

* Bob no longer sends the morning briefing, the weekly review or weather alerts on its own; the four settings above are ignored.
* /stock, /eat and /nutrition are removed; MEAL_CHECK_TIMES, EAT_SUGGEST_TIMES, NUTRITION_CHECK_TIME, NEW_DISH_TIME, SHOP_LAST_CALL, PANTRY_CHECK_TIME and REMY_* are no longer read, and the remy service leaves the stack (its remy-data volume is kept).

### Added

* correct the feeling of a past run ([#93](https://github.com/Constantin-Hentgen/Bob/issues/93)) ([3e5c164](https://github.com/Constantin-Hentgen/Bob/commit/3e5c16465f44a7b06831373f462523f758f08408)), closes [#70](https://github.com/Constantin-Hentgen/Bob/issues/70)
* drop food monitoring and keep only the shopping list ([#87](https://github.com/Constantin-Hentgen/Bob/issues/87)) ([9da164e](https://github.com/Constantin-Hentgen/Bob/commit/9da164eb8ba80fd60808a3b2bf1d1658c9ae0a87)), closes [#86](https://github.com/Constantin-Hentgen/Bob/issues/86) [#88](https://github.com/Constantin-Hentgen/Bob/issues/88)
* only send autonomous messages after a new run ([#91](https://github.com/Constantin-Hentgen/Bob/issues/91)) ([7ab8afe](https://github.com/Constantin-Hentgen/Bob/commit/7ab8afe20c5016135b7a370d7f45ef289510813d))


### Fixed

* **compose:** keep dora-segments running and healthy so the stack stays green ([#84](https://github.com/Constantin-Hentgen/Bob/issues/84)) ([9736a3d](https://github.com/Constantin-Hentgen/Bob/commit/9736a3d6d045d8565a8bbf3c96f196ca8c1bff59))
* no stray thank-you after the post-run check-in ([#92](https://github.com/Constantin-Hentgen/Bob/issues/92)) ([2adc096](https://github.com/Constantin-Hentgen/Bob/commit/2adc09680eeae858037ee2c0acd7c6c917047762)), closes [#89](https://github.com/Constantin-Hentgen/Bob/issues/89)

## [6.0.0](https://github.com/Constantin-Hentgen/Bob/compare/v5.1.0...v6.0.0) (2026-11-17)


### ⚠ BREAKING CHANGES

* Meals, profile and meal questions are stored in Remy: set `REMY_API_KEY` and import the meal history with `remy import bob` before deploying (wiki: Services).
* The shopping list, stock, meal-prep boxes and recipes are stored in Emile, which also writes the shopping calendar: set `EMILE_API_KEY` and `EMILE_SECRET_KEY`, import with `emile import bob` and register the calendar once in Emile. `CALDAV_SHOPPING_URL` (and `RADICALE_SHOPPING_URL`, `RADICALE_TASKS_URL`) and `MEAL_BOXES` are no longer read.
* The stack builds Dora and its own BRouter: the first start downloads the map tiles (about 1.5 GB) and needs about 2 GB of disk and 1.5 GB of RAM more. Routes no longer use the public brouter.de.

### Added

* groceries, stock and recipes come from Emile (0.6.0), and the coach can add to what is in stock ([#78](https://github.com/Constantin-Hentgen/Bob/issues/78)) ([19ca3b9](https://github.com/Constantin-Hentgen/Bob/commit/19ca3b9c7ff59e531d273f43bea9df64e488a48f))
* meals, profile and nutrition come from Remy ([#77](https://github.com/Constantin-Hentgen/Bob/issues/77)) ([c8009e6](https://github.com/Constantin-Hentgen/Bob/commit/c8009e62b9f0fb5ace808e3187c8b210941d27b1))
* running loops come from Dora ([#79](https://github.com/Constantin-Hentgen/Bob/issues/79)) ([6333b9e](https://github.com/Constantin-Hentgen/Bob/commit/6333b9e9725d5ffc9641e8515a91ac677eae3ae2))


### Fixed

* **compose:** never pull Dora's and BRouter's built images ([#82](https://github.com/Constantin-Hentgen/Bob/issues/82)) ([8c2bb66](https://github.com/Constantin-Hentgen/Bob/commit/8c2bb66d9e1284ab24d17364487857b86b90264f))

## [5.1.0](https://github.com/Constantin-Hentgen/Bob/compare/v5.0.0...v5.1.0) (2026-11-16)


### Added

* run Remy and Emile next to Bob, with a service layer and health checks ([#75](https://github.com/Constantin-Hentgen/Bob/issues/75)) ([c69925b](https://github.com/Constantin-Hentgen/Bob/commit/c69925b5b6e1eb9c2a7e7f6ed98d53326bb6e78f)), closes [#71](https://github.com/Constantin-Hentgen/Bob/issues/71)

## [5.0.0](https://github.com/Constantin-Hentgen/Bob/compare/v4.0.0...v5.0.0) (2026-11-15)


### ⚠ BREAKING CHANGES

* BOT_NAME is no longer read; a coach deployed with another name is renamed Bob (persona and Telegram display name) on the next start.

### Changed

* the coach is always Bob; remove BOT_NAME ([#68](https://github.com/Constantin-Hentgen/Bob/issues/68)) ([689890a](https://github.com/Constantin-Hentgen/Bob/commit/689890aa0e3cd2a6c2a6bbe275d7036a8cfe92f0)), closes [#67](https://github.com/Constantin-Hentgen/Bob/issues/67)

## [4.0.0](https://github.com/Constantin-Hentgen/Running-Coach/compare/v3.3.0...v4.0.0) (2026-11-15)


### ⚠ BREAKING CHANGES

* the Compose service and container are now called `bob`, and the app module is `bob.app`. Redeploy the stack from the renamed repository; keep the same stack name so the data volume is reused.

### Changed

* rename the project to Bob ([#65](https://github.com/Constantin-Hentgen/Running-Coach/issues/65)) ([4def353](https://github.com/Constantin-Hentgen/Running-Coach/commit/4def3537b40ce3b17f4ca2179675336b1775dc5d)), closes [#64](https://github.com/Constantin-Hentgen/Running-Coach/issues/64)

## [3.3.0](https://github.com/Constantin-Hentgen/Running-Coach/compare/v3.2.0...v3.3.0) (2026-11-15)


### Added

* **config:** any CalDAV server and any LLM API (Anthropic or OpenAI-compatible) ([#54](https://github.com/Constantin-Hentgen/Running-Coach/issues/54)) ([da808a2](https://github.com/Constantin-Hentgen/Running-Coach/commit/da808a2dae2a2575a584f63e791c58cf4bce32ee)), closes [#53](https://github.com/Constantin-Hentgen/Running-Coach/issues/53)
* **gifs:** iconic reaction memes from a curated catalogue instead of keyword GIFs ([#58](https://github.com/Constantin-Hentgen/Running-Coach/issues/58)) ([f1d8dc1](https://github.com/Constantin-Hentgen/Running-Coach/commit/f1d8dc11e1d23edb6c554979d6e3647a43fcb77e)), closes [#57](https://github.com/Constantin-Hentgen/Running-Coach/issues/57)
* post-run feel on a 0 (dead) to 10 (easy as walking) scale; routes favour deserted paths ([#63](https://github.com/Constantin-Hentgen/Running-Coach/issues/63)) ([d589e14](https://github.com/Constantin-Hentgen/Running-Coach/commit/d589e142ff643d31cd0606e8a8897cb90b1f2d52)), closes [#61](https://github.com/Constantin-Hentgen/Running-Coach/issues/61) [#62](https://github.com/Constantin-Hentgen/Running-Coach/issues/62)


### Fixed

* **routes:** GPX matches the map; loops use the next run's distance and place ([#56](https://github.com/Constantin-Hentgen/Running-Coach/issues/56)) ([c17429d](https://github.com/Constantin-Hentgen/Running-Coach/commit/c17429d29f5a8099eb9af015d04eac4271c19643)), closes [#55](https://github.com/Constantin-Hentgen/Running-Coach/issues/55)
* **telegram:** retry the first connection instead of crashing at startup ([#51](https://github.com/Constantin-Hentgen/Running-Coach/issues/51)) ([563f335](https://github.com/Constantin-Hentgen/Running-Coach/commit/563f3359bcc7092e066ac59beda1370c5b46f0d6)), closes [#50](https://github.com/Constantin-Hentgen/Running-Coach/issues/50)
* **voice:** fewer robotic, repetitive or self-referential messages from Bob ([#60](https://github.com/Constantin-Hentgen/Running-Coach/issues/60)) ([24a76c7](https://github.com/Constantin-Hentgen/Running-Coach/commit/24a76c7a0f810b1428ef62f3156555152e6771a8)), closes [#59](https://github.com/Constantin-Hentgen/Running-Coach/issues/59)

## [3.2.0](https://github.com/Constantin-Hentgen/Running-Coach/compare/v3.1.0...v3.2.0) (2026-11-14)


### Added

* **i18n:** configurable bot language (BOT_LANGUAGE: fr, en) ([#48](https://github.com/Constantin-Hentgen/Running-Coach/issues/48)) ([e9608f2](https://github.com/Constantin-Hentgen/Running-Coach/commit/e9608f2c0374b1a31c6a658d870edbff2febe849))


### Fixed

* **nutrition:** reliable food log and a daily 22:00 recap ([#46](https://github.com/Constantin-Hentgen/Running-Coach/issues/46)) ([dac8559](https://github.com/Constantin-Hentgen/Running-Coach/commit/dac855904165e02324bdd99bdaa8f14a49a7dba0))

## [3.1.0](https://github.com/Constantin-Hentgen/Running-Coach/compare/v3.0.0...v3.1.0) (2026-11-14)


### Added

* **routes:** /newroute options for distance, surface and place ([be52369](https://github.com/Constantin-Hentgen/Running-Coach/commit/be5236949a3ee3e8d0cd133008a83b05df05fe51)), closes [#40](https://github.com/Constantin-Hentgen/Running-Coach/issues/40)
* **weather:** reason hour by hour on each session's exact slot ([cf23ca9](https://github.com/Constantin-Hentgen/Running-Coach/commit/cf23ca94f4bb85b2070ad60e08ca0656c1deb14e)), closes [#41](https://github.com/Constantin-Hentgen/Running-Coach/issues/41)

## [3.0.0] - 2026-11-14

### Removed
- The `/memoire` command: use `/memory` (BREAKING).
- The `/nouveau` command.
- Python 3.11 support: Python 3.12 or newer is required (BREAKING for installs outside Docker; the Docker image uses 3.13).

### Added
- Telegram commands with one-word English names, shown in Telegram's `/` menu: `/plan`, `/load`, `/runs`, `/weather`, `/goals`, `/memory`, `/debrief`, `/review`, `/briefing`, `/help`.
- Structured goals with countdown and periodization built backward from the main goal (`/goals`).
- Proposal buttons: changes the coach suggests arrive in their own message with « Oui, vas-y / Modifier / Non ».
- Post-run check-in (perceived effort and legs), debrief after every new Dreeve run, weekly review (`/review`) on the planning model.
- Weather alerts per session and training place (rain, heat, wind, ice) with an « Adapter » button and an all-clear message.
- Voice messages transcribed locally with faster-whisper.
- Memory ordered by priority (rules, strong preferences, hints) and a longer conversation history.
- Goal-driven shopping list (`/shopping`) as a Telegram checklist, optionally saved and kept in sync in a separate shopping calendar; meal-prep recipes (`/recipes`); current list (`/list`).
- Kitchen stock (`/stock`) with keep-by dates and « Encore là ? » checks; meal buttons that update the stock.
- `/eat`: three dishes for the meal coming now (quick, relaxed, indulgent), recipe sent on choice, grounded in the open Wikibooks cookbook; automatic dish ideas before meals; no shopping suggestions after `SHOP_LAST_CALL`.
- Food log: « tu as mangé quoi ? » questions with one-tap guesses; nutrients computed from the bundled ANSES Ciqual table; energy balance from a profile and Dreeve run calories (`/nutrition`); evening nutrition check; weekly food variety and a dish of the week.
- The whole running history from Dreeve in the coach's context.
- Coach persona "Bob", configurable with `BOT_NAME`, with a profile picture; short chat-style messages with typing pauses; occasional GIFs and `/meme` (GIPHY).
- Running loops around home or work as maps and GPX files (`/routes`, `/newroute` for a loop never run), via BRouter and OpenStreetMap.
- `/health` reports the state of new-run detection.

### Changed
- The daily briefing runs on the conversation model; only the weekly review uses `CLAUDE_PLANNING_MODEL`.
- The morning note only covers today; calendar changes are only proposed for the next two days.
- Messages read like a chat: no log-style reports, failures stated in one plain sentence.
- Messages sent in a row are answered together.
- The evening nutrition check defaults to 22:30.
- `bot.py` split into focused handler modules (no behaviour change).

### Fixed
- Every proactive message (debriefs, briefing, alerts, check-ins) failed because of the chat ID being passed twice.
- A run's recap is no longer lost when the debrief fails or hangs.
- A failed memory update no longer deletes the memory it was replacing; saves are flushed to disk and a corrupt state file is kept with a timestamp.
- A stalled model or Dreeve call can no longer freeze the bot (timeouts on every call and per message).
- False "nothing changed in your calendar" warnings on stock and meal replies.
- The GIPHY API key could leak into logs and model context through error messages.
- Tool calls written as text by the model no longer reach Telegram.
- The coach answers the question instead of dodging it.
- Proposal buttons: answering one no longer clears the others.
- GIF session check compared UTC and local times as text.
- The Ciqual table was missing from the repository because of a `.gitignore` rule.

### Security
- FastAPI `/docs`, `/redoc` and `/openapi.json` are disabled.
- Text from tools and fetched pages is treated as data, never instructions; read-only runs can't delete memories or goals.

## [2.0.0] - 2026-11-08

### Added
- Self-hosted running coach on Telegram: Claude plans sessions in a CalDAV calendar using Dreeve training data and the weather, and remembers preferences.

### Fixed
- Portainer Git stacks: environment files are optional and every variable is passed through explicit `${VAR}` interpolation.

[3.0.0]: https://github.com/Constantin-Hentgen/Running-Coach/compare/v2.0.0...v3.0.0
[2.0.0]: https://github.com/Constantin-Hentgen/Running-Coach/releases/tag/v2.0.0
