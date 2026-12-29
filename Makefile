.DEFAULT_GOAL := help

.PHONY: help init validate test index workspace stats sync-skills export-executive proactive-init automations automation-plan automation-run release-check opencode opencode-doctor new-view

# OpenCode runtime: load ./.env, else the harness .env (same variable contract).
HARNESS_SOURCE ?= ../ml-python-base
OPENCODE_ENV ?= $(firstword $(wildcard .env $(HARNESS_SOURCE)/.env))

help:  ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

init:  ## Instantiate: make init ORG="Acme Inc." [PROFILE=consulting|delivery-oversight|development|full|team|engineering-management|consulting-company|client-engagement|org-layer|executive-management]
	@test -n "$(ORG)" || (echo "Usage: make init ORG=\"Acme Inc.\" [PROFILE=full]" && exit 1)
	python3 scripts/init_brain.py --org "$(ORG)" --profile "$(or $(PROFILE),full)"

validate:  ## Structure (per config), links, duplicate IDs, Canvas links, work-unit frontmatter, index staleness, debt
	python3 scripts/validate_structure.py

test:  ## Run the template's own tests (standard library only)
	python3 -m unittest discover -s tests -v

index:  ## Regenerate generated indexes (03-work, 06-decisions, 05-requirements)
	python3 scripts/build_indexes.py

workspace:  ## Clone all repos from 04-architecture/repos.yaml as siblings of this brain
	python3 scripts/clone_workspace.py

stats:  ## Content stats per active module
	@python3 -c "import json,pathlib; cfg=json.load(open('brain.config.json')); \
mods=[m for m,on in cfg['modules'].items() if on and pathlib.Path(m).is_dir()]; \
print('Files and words per active module:'); \
[print('  %-20s %3d files %7d words' % (m, len(list(pathlib.Path(m).rglob('*.md'))), sum(len(p.read_text(encoding='utf-8').split()) for p in pathlib.Path(m).rglob('*.md')))) for m in mods]"

sync-skills:  ## Sync working skills from the harness + regenerate tool projections
	python3 scripts/sync_skills.py

export-executive:  ## Export executive skills for a chat interface: make export-executive [SET=pilot|full] [SKILL=name] [LAYOUT=folder|root] [WITH_PROFILE=1]
	python3 scripts/export_skill_pack.py --pack executive --set "$(or $(SET),full)" --layout "$(or $(LAYOUT),folder)" $(if $(SKILL),--skill "$(SKILL)") $(if $(WITH_PROFILE),--with-profile)

proactive-init:  ## Create proactive/proactive.config.json from the example (never overwrites)
	@if [ -f proactive/proactive.config.json ]; then echo "proactive/proactive.config.json already exists; left untouched"; \
	else cp proactive/proactive.config.example.json proactive/proactive.config.json && echo "Created proactive/proactive.config.json. Set \"proactive\": true in brain.config.json, then: make validate"; fi

automations:  ## List the automation catalog as this instance sees it
	@python3 scripts/proactive.py list

automation-plan:  ## Dry run of one automation, writes nothing: make automation-plan ID=daily_brief
	@test -n "$(ID)" || (echo "Usage: make automation-plan ID=<automation-id>" && exit 1)
	@python3 scripts/proactive.py plan "$(ID)"

automation-run:  ## Manual run of one automation (records it, hands off to the assistant): make automation-run ID=daily_brief [DRY_RUN=1]
	@test -n "$(ID)" || (echo "Usage: make automation-run ID=<automation-id> [DRY_RUN=1]" && exit 1)
	@python3 scripts/proactive.py run "$(ID)" $(if $(DRY_RUN),--dry-run)

release-check:  ## Before publishing: nothing instance-specific, personal or stray would ship
	python3 scripts/release_check.py

new-view:  ## Create a new empty Canvas view: make new-view NAME=my-view
	@test -n "$(NAME)" || (echo "Usage: make new-view NAME=my-view" && exit 1)
	@case "$(NAME)" in */*) echo "NAME must not contain '/' — pass a flat slug (e.g. NAME=my-view), not a path"; exit 1;; esac
	@if [ -f "maps/$(NAME).canvas" ]; then echo "maps/$(NAME).canvas already exists — pick another name or edit it directly"; exit 1; fi
	@mkdir -p maps
	@cp maps/_templates/blank.canvas "maps/$(NAME).canvas"
	@echo "Created maps/$(NAME).canvas — open it in Obsidian and start editing."

opencode:  ## Launch the OpenCode TUI with .env loaded (falls back to ../ml-python-base/.env)
	@command -v opencode >/dev/null 2>&1 || { echo "❌ opencode not found. Install: brew install anomalyco/tap/opencode"; exit 1; }
	@[ -n "$(OPENCODE_ENV)" ] || echo "⚠️  no .env found here or in $(HARNESS_SOURCE) — copy .env.example to .env (or use 'opencode auth login' / the /models picker)."
	@set -a; [ -n "$(OPENCODE_ENV)" ] && . "$(OPENCODE_ENV)"; set +a; opencode

opencode-doctor:  ## Check opencode install, which .env is loaded, and endpoint reachability
	@set -a; [ -n "$(OPENCODE_ENV)" ] && . "$(OPENCODE_ENV)"; set +a; \
	if command -v opencode >/dev/null 2>&1; then echo "✅ opencode: $$(opencode --version 2>/dev/null || echo installed)"; \
	else echo "❌ opencode not installed (brew install anomalyco/tap/opencode)"; fi; \
	if [ -n "$(OPENCODE_ENV)" ]; then echo "✅ env file: $(OPENCODE_ENV)"; \
	else echo "–  env file: none (.env or $(HARNESS_SOURCE)/.env) — copy .env.example to .env"; fi; \
	echo "–  build model: $${OPENCODE_MODEL:-<unset>}   plan model: $${OPENCODE_MODEL_PLAN:-<unset>}   small: $${OPENCODE_SMALL_MODEL:-<unset>}"; \
	for pair in "Ollama=$$OLLAMA_BASE_URL" "LM_Studio=$$LMSTUDIO_BASE_URL"; do \
	  name=$${pair%%=*}; url=$${pair#*=}; \
	  if [ -z "$$url" ]; then echo "–  $$name: not configured in .env"; continue; fi; \
	  if curl -fsS --max-time 4 "$$url/models" >/dev/null 2>&1; then echo "✅ $$name reachable: $$url"; \
	  else echo "❌ $$name unreachable: $$url (is the host up and the server listening?)"; fi; \
	done; \
	if [ -n "$$GATEWAY_BASE_URL" ]; then \
	  if curl -fsS --max-time 4 "$$GATEWAY_BASE_URL/models" -H "Authorization: Bearer $$GATEWAY_TOKEN" >/dev/null 2>&1; then echo "✅ AI Gateway reachable: $$GATEWAY_BASE_URL"; \
	  else echo "❌ AI Gateway unreachable: $$GATEWAY_BASE_URL (is the gateway running on :4000 and GATEWAY_TOKEN correct?)"; fi; \
	else echo "–  AI Gateway: GATEWAY_BASE_URL not set (using direct ollama/lmstudio providers)"; fi

# Optional modules. No install, database or listener on the default path.
BRAIN_PYTHON ?= python3
.PHONY: brain-mcp brain-migrate brain-record brain-db-up brain-db-stop
brain-mcp:  ## Serve the selected project on MCP stdio
	@$(BRAIN_PYTHON) scripts/brain_runtime.py serve

brain-migrate:  ## Apply the optional PostgreSQL schema
	@$(BRAIN_PYTHON) scripts/brain_runtime.py migrate

brain-record:  ## Read one signal reference from stdin
	@$(BRAIN_PYTHON) scripts/brain_runtime.py record

brain-db-up:  ## Start a dedicated local PostgreSQL instance
	docker compose -f runtime/compose.yaml up -d --wait

brain-db-stop:  ## Stop local PostgreSQL and keep its volume
	docker compose -f runtime/compose.yaml stop

.PHONY: brain-up brain-stop brain-job
brain-up:  ## Build and start the local panel, scheduler and HTTP MCP
	docker compose -f runtime/web.compose.yaml up --build -d --wait

brain-stop:  ## Stop the web runtime, preserving schedules
	docker compose -f runtime/web.compose.yaml stop

brain-job:  ## Run one local report manually, e.g. JOB=project_review
	@$(BRAIN_PYTHON) scripts/brain_workers.py "$(JOB)"
