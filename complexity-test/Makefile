.SHELLFLAGS := -eu -o pipefail -c

APLCE_REPO       ?= https://github.com/auraecosystem/APLCE.git
APLCE_DIR        ?= ./APLCE
APLCE_REF        ?= main
SCHEME_RUNNER    ?= scheme
TEST_FILE        ?= complexity-test.scm
LC_ALL           ?= C
TZ               ?= UTC
SOURCE_DATE_EPOCH ?= 0

.PHONY: test-aplce clean-aplce

test-aplce:
	@set -euo pipefail; \
	if [ -d "$(APLCE_DIR)/.git" ]; then \
		git -C "$(APLCE_DIR)" fetch --prune --depth 1 origin "$(APLCE_REF)"; \
		git -C "$(APLCE_DIR)" checkout --detach FETCH_HEAD; \
	else \
		git clone --depth 1 --branch "$(APLCE_REF)" "$(APLCE_REPO)" "$(APLCE_DIR)"; \
	fi; \
	test -f "$(APLCE_DIR)/$(TEST_FILE)" || { \
		printf 'missing %s in %s\n' "$(TEST_FILE)" "$(APLCE_DIR)" >&2; \
		exit 1; \
	}; \
	env -i \
		PATH="$$PATH" \
		HOME="$${HOME:-/tmp}" \
		LC_ALL="$(LC_ALL)" \
		TZ="$(TZ)" \
		SOURCE_DATE_EPOCH="$(SOURCE_DATE_EPOCH)" \
		"$(SCHEME_RUNNER)" --script "$(APLCE_DIR)/$(TEST_FILE)"

clean-aplce:
	rm -rf "$(APLCE_DIR)"
