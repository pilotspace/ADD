#!/bin/sh
# seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
#
#   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
#   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
#   sh seal.sh check    <slug>
#   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
#   sh seal.sh accept   <slug> <name>          # a human, never the agent
#   sh seal.sh audit    [<base ref>]           # CI: every task changed since <base>
#
# Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
# survive a squash merge once pushed. Exit codes: 0 ok · 1 usage · 2 refused · 3 seal broken.
set -u

die() { echo "seal: $2" >&2; exit "$1"; }
task() { echo ".add/tasks/$1.md"; }
TAGS() {  # seal points in order: freeze, then refreeze-1, -2, … (numeric)
  git tag -l "add/$1/freeze"
  git tag -l "add/$1/refreeze-*" | awk -F- '{print $NF "\t" $0}' | sort -n | cut -f2
}
POINTS() {  # seal-point commits, oldest first: the tags, or (no tags fetched) the commit subjects
  if [ -n "$(git tag -l "add/$1/freeze")" ]; then
    for tg in $(TAGS "$1"); do git rev-parse "$tg^{commit}"; done
  else
    git log --reverse --format='%H%x09%s' | awk -F'\t' -v a="freeze($1)" -v b="refreeze($1)" 'index($2,a)==1 || index($2,b)==1 {print $1}'
  fi
}

# The commit a seal point names: its tag, else the first commit whose subject starts with it.
point_commit() {  # $1 slug $2 kind(freeze|refreeze-n)
  c=$(git rev-parse -q --verify "refs/tags/add/$1/$2^{commit}" 2>/dev/null) && { echo "$c"; return; }
  [ "$2" = freeze ] || return 1
  git log --reverse --format='%H%x09%s' | awk -F'\t' -v p="freeze($1)" 'index($2,p)==1{print $1; exit}'
}

# The task file without what may change after the seal: status:, ## EVIDENCE and ## LOG.
norm_task() {
  awk '/^status:/{next} /^## (EVIDENCE|LOG)/{skip=1; next} /^## /{skip=0} !skip'
}

# Rough assertion count of check files at a commit: assert / expect( / should / .to… / t.Error.
asserts() {  # $1 commit, rest: paths
  c=$1; shift; n=0
  for p in "$@"; do
    case $p in .add/*) continue;; esac
    k=$(git show "$c:$p" 2>/dev/null | grep -cE 'assert|expect\(|should|\.to[A-Z(]|t\.(Error|Fatal)|require\.' )
    n=$((n + ${k:-0}))
  done
  echo "$n"
}
check_ids() {  # $1 commit $2 task path → sorted check ids in ## CHECKS
  git show "$1:$2" 2>/dev/null | awk '/^## CHECKS/{on=1;next} /^## /{on=0} on && /^- C[0-9]+/{sub(/^- /,"");print $1}' | sort -u
}

run_red() {  # $1 check cmd $2 out file $3 label → 0 when red for the right reason
  { echo "### $3 · $(date -u +%Y-%m-%dT%H:%M:%SZ)"; sh -c "$1" 2>&1; echo "### exit $?"; } >>"$2"
  rc=$(tail -1 "$2" | awk '{print $3}')
  [ "$rc" = 0 ] && return 2
  tail -n 200 "$2" | grep -qE "ImportError|ModuleNotFoundError|SyntaxError|IndentationError|Cannot find module|ERR_MODULE_NOT_FOUND|error TS[0-9]+|undefined: |cannot find package|no required module" && return 3
  return 0
}

set_status() {  # $1 file $2 from-regex $3 to
  awk -v f="$2" -v t="$3" 'BEGIN{done=0} !done && $0 ~ "^status: *(" f ")[ \t]*(#.*)?$" {print "status: " t; done=1; next} {print}' "$1" >"$1.tmp" && mv "$1.tmp" "$1"
}

risks_of() { awk '/^risks:/{sub(/[ \t]#.*$/,"");print;exit}' "$1"; }
high_risk() { risks_of "$1" | grep -qiE 'secur|auth|privacy|injection|secret|data[ _-]*loss|migrat'; }
is_floor() (  # $1 task file → 0 when a second reader is due: high risk, data, gives:, or a floor path in scope:
  set -f  # floor_paths: and scope: hold patterns, not files to expand
  high_risk "$1" && exit 0
  risks_of "$1" | grep -qi 'data' && exit 0
  awk 'NR>1 && /^---$/{exit} /^gives:/{v=$0; sub(/^gives: */,"",v); sub(/[ \t]*#.*$/,"",v); if (v!="" && v!="[]") f=1; g=1; next} g && /^  *- /{f=1} !/^  /{g=0} END{exit !f}' "$1" && exit 0
  floor=$(awk '/^floor_paths:/{sub(/^floor_paths: *\[?/,"");sub(/\].*$/,"");gsub(/, */," ");print;exit}' .add/PROJECT.md 2>/dev/null)
  for sp in $(awk '/^scope:/{sub(/^scope: *\[/,"");sub(/\].*$/,"");gsub(/, */," ");print;exit}' "$1"); do
    for g in $floor; do case $sp in $g) exit 0;; esac; done
  done
  exit 1
)
has_reader() { grep -qiE 'second reader \(' "$1"; }

cmd=${1:-}; [ $# -gt 0 ] && shift
case $cmd in
freeze)
  [ $# -ge 3 ] || die 1 "usage: freeze <slug> '<check>' <check files...> [-- <stubs...>]"
  slug=$1 chk=$2; shift 2; t=$(task "$slug")
  [ -f "$t" ] || die 1 "$t not found"
  [ -n "$(point_commit "$slug" freeze 2>/dev/null)" ] && die 2 "$slug is already frozen: use refreeze"
  checks="" stubs="" side=c
  for a in "$@"; do if [ "$a" = -- ]; then side=s; elif [ $side = c ]; then checks="$checks $a"; else stubs="$stubs $a"; fi; done
  for f in $checks $stubs; do [ -e "$f" ] || die 1 "$f not found"; done
  [ -n "$checks" ] || die 1 "name at least one check file"
  is_floor "$t" && ! has_reader "$t" &&
    die 2 "refused: floor task without a second reader. Reread it with the counter-lens, then log 'second reader (self): <what you found>' (or '(fresh subagent)') under ## LOG"
  red=".add/tasks/$slug.red"; : >"$red"
  run_red "$chk" "$red" "freeze"; r=$?
  [ $r = 2 ] && { rm -f "$red"; die 2 "refused: the checks pass — a seal needs them red"; }
  [ $r = 3 ] && die 2 "refused: red on an import or syntax error, not on behavior (see $red)"
  printf '%s\n' "$t" "$red" ".add/tasks/$slug.seal" $checks >".add/tasks/$slug.seal"
  set_status "$t" direction build
  goal=$(awk '/^goal:/{sub(/^goal: */,"");print;exit}' "$t")
  # shellcheck disable=SC2086
  git add "$t" "$red" ".add/tasks/$slug.seal" $checks $stubs && git commit -qm "freeze($slug): ${goal:-sealed}" \
    && git tag "add/$slug/freeze" && echo "sealed $slug at $(git rev-parse --short HEAD)" ;;
refreeze)
  [ $# -ge 4 ] || die 1 "usage: refreeze <slug> '<check>' '<why>' <check files...> [--approved-by <name>]"
  slug=$1 chk=$2 why=$3; shift 3; t=$(task "$slug"); appr="" files=""
  while [ $# -gt 0 ]; do case $1 in --approved-by) appr=${2:-}; shift 2;; *) files="$files $1"; shift;; esac; done
  F=$(point_commit "$slug" freeze) || true; [ -n "${F:-}" ] || die 1 "$slug was never frozen"
  prev=$(POINTS "$slug" | tail -1); prev=${prev:-$F}
  seal=".add/tasks/$slug.seal"
  for f in $files; do grep -qxF "$f" "$seal" || echo "$f" >>"$seal"; done
  # shellcheck disable=SC2046
  git add "$t" "$seal" $files
  # Loosening: a check id dropped from CHECKS, or fewer assertions in the sealed check files.
  tmpc=$(git write-tree) && tmpc=$(echo tmp | git commit-tree "$tmpc" -p HEAD)
  i0=$(mktemp); i1=$(mktemp); check_ids "$prev" "$t" >"$i0"; check_ids "$tmpc" "$t" >"$i1"
  gone=$(comm -23 "$i0" "$i1" | tr '\n' ' '); rm -f "$i0" "$i1"; gone=${gone% }
  # shellcheck disable=SC2046
  a0=$(asserts "$prev" $(cat "$seal")); a1=$(asserts "$tmpc" $(cat "$seal"))
  loose=""; [ -n "$gone" ] && loose="checks removed: $gone"
  [ "$a1" -lt "$a0" ] && loose="${loose:+$loose; }assertions $a0 → $a1"
  [ -n "$loose" ] && [ -z "$appr" ] && { git reset -q; die 2 "refused: this refreeze loosens the seal ($loose); it needs --approved-by <the human who agreed>"; }
  # Re-prove red: the changed checks against the code as it was at the freeze.
  wt=$(mktemp -d); git worktree add -q --detach "$wt" "$F" || die 1 "cannot create a worktree at the freeze"
  for f in $files "$t"; do mkdir -p "$wt/$(dirname "$f")"; cp "$f" "$wt/$f"; done
  red="$PWD/.add/tasks/$slug.red"; ( cd "$wt" && run_red "$chk" "$red" "refreeze: $why (on the freeze's code)" ); r=$?
  git worktree remove --force "$wt"
  [ $r = 2 ] && { git reset -q; die 2 "refused: the changed checks pass on the pre-build code — they prove nothing"; }
  [ $r = 3 ] && { git reset -q; die 2 "refused: red on an import or syntax error (see $red)"; }
  n=$(( $(POINTS "$slug" | wc -l) ))
  msg="refreeze($slug): $why"; [ -n "$loose" ] && msg="$msg

Loosened: $loose
Approved-by: $appr"
  git add "$red" && git commit -qm "$msg" && git tag "add/$slug/refreeze-$n" && echo "refrozen $slug ($n)" ;;
check)
  [ $# -eq 1 ] || die 1 "usage: check <slug>"
  slug=$1; t=$(task "$slug"); seal=".add/tasks/$slug.seal"; bad=0
  F=$(point_commit "$slug" freeze) || true; [ -n "${F:-}" ] || die 3 "no freeze for $slug"
  [ -s ".add/tasks/$slug.red" ] || { echo "MISSING .add/tasks/$slug.red"; bad=1; }
  L=$(POINTS "$slug" | tail -1); L=${L:-$F}
  [ -f "$seal" ] || die 3 "no $seal (frozen before seal.sh?)"
  # Verified (done/review) after the last seal point: the seal held from freeze to verify. Later
  # tasks may change these checks, so compare at the verify commit, not at HEAD.
  V=$(git rev-parse -q --verify "refs/tags/add/$slug/verify^{commit}" 2>/dev/null) ||
    V=$(git log -1 --format=%H --grep="^verify($slug)")
  if [ -n "$V" ] && git merge-base --is-ancestor "$L" "$V" 2>/dev/null &&
     git show "$V:$t" 2>/dev/null | grep -qE '^status: *(done|review)'; then at=$V; else at=; fi
  while read -r p; do
    [ -n "$p" ] || continue
    if [ "$p" = "$t" ]; then
      if [ -n "$at" ]; then now=$(git show "$at:$p" | norm_task); else now=$(norm_task <"$p"); fi
      [ "$(git show "$L:$p" 2>/dev/null | norm_task)" = "$now" ] || { echo "CHANGED $p (outside a refreeze)"; bad=1; }
    else
      git diff --quiet "$L" $at -- "$p" 2>/dev/null || { echo "CHANGED $p (outside a refreeze)"; bad=1; }
    fi
  done <"$seal"
  for c in $(POINTS "$slug" | tail -n +2); do
    body=$(git log -1 --format=%B "$c")
    echo "REFREEZE $(git tag --points-at "$c" | grep "^add/$slug/refreeze" || git rev-parse --short "$c"): $(echo "$body" | head -1)"
    echo "$body" | grep -q '^Loosened:' && { echo "$body" | grep -q '^Approved-by: .' || { echo "  LOOSENED WITHOUT APPROVAL"; bad=1; }; echo "  $(echo "$body" | grep -E '^(Loosened|Approved-by):' | tr '\n' ' ')"; }
  done
  [ $bad = 0 ] && echo "seal intact: $slug (freeze $(git rev-parse --short "$F"), last seal point $(git rev-parse --short "$L"))"
  exit $((bad * 3)) ;;
verify)
  [ $# -eq 2 ] || die 1 "usage: verify <slug> PASS|RISK-ACCEPTED|HARD-STOP"
  slug=$1 v=$2; t=$(task "$slug")
  sh "$0" check "$slug" >/dev/null || [ "$v" = HARD-STOP ] || die 3 "the seal is broken: run check; the verdict can only be HARD-STOP"
  grep -q "^verdict: $v" "$t" || die 1 "write ## EVIDENCE with 'verdict: $v' first"
  case $v in PASS) set_status "$t" build done;; RISK-ACCEPTED) set_status "$t" build review;; HARD-STOP) :;; *) die 1 "bad verdict $v";; esac
  git add "$t"; [ -d ".add/probes/$slug" ] && git add ".add/probes/$slug"
  git commit -qm "verify($slug): $v" && git tag -f "add/$slug/verify" >/dev/null && echo "verified $slug: $v" ;;
accept)
  [ $# -ge 2 ] || die 1 "usage: accept <slug> <name>"
  slug=$1; shift; who="$*"; t=$(task "$slug")
  grep -q '^status: review$' "$t" || die 2 "$slug is not at status: review"
  set_status "$t" review done; git add "$t"
  git commit -qm "accept($slug): $who

Accepted-by: $who" && git tag "add/$slug/accepted" && echo "accepted $slug by $who" ;;
audit)
  base=${1:-}; fail=0
  if [ -n "$base" ]; then list=$(git diff --name-only "$base" HEAD -- '.add/tasks/*.md' | sed 's#^\.add/tasks/##;s#\.md$##' | sort -u)
  else list=$(ls .add/tasks/*.md 2>/dev/null | sed 's#^\.add/tasks/##;s#\.md$##'); fi
  for s in $list; do
    t=$(task "$s"); [ -f "$t" ] || continue
    st=$(awk '/^status:/{print $2;exit}' "$t")
    [ -f ".add/tasks/$s.seal" ] || { [ "$st" = direction ] || [ "$st" = dropped ] || echo "LEGACY $s (no .seal; not audited)"; continue; }
    tf=0; p() { echo "FAIL $s: $1"; tf=1; fail=1; }
    out=$(sh "$0" check "$s" 2>&1) || p "seal: $(echo "$out" | grep -E 'CHANGED|MISSING|LOOSENED|no ' | tr '\n' ';')"
    verdict=$(awk '/^verdict:/{print $2;exit}' "$t")
    if [ "$st" = done ]; then
      [ -n "$verdict" ] || p "done without a verdict"
      if [ "$verdict" = RISK-ACCEPTED ]; then
        acc=$(git log --format=%H --grep="^accept($s)" | head -1)
        [ -n "$acc" ] || git rev-parse -q --verify "refs/tags/add/$s/accepted" >/dev/null || p "RISK-ACCEPTED at done without an accept($s) commit"
        [ -n "$acc" ] && git log -1 --format=%B "$acc" | grep -qi 'Co-Authored-By: *Claude' && p "accept($s) was made by the agent"
      fi
    fi
    # High risk (security, authorization, privacy, data loss, migration): one fresh subagent, as second
    # reader or as refuter, and refute probes. Any other floor or data task: a second reader line.
    if high_risk "$t"; then
      grep -viE '(no|not a|without a) fresh' "$t" |
        grep -qiE '(second reader|refuter?)( *\(| *= *)[^.;)]{0,40}fresh[ -]([a-z-]+ )?subagent' ||
        p "high-risk task without a fresh subagent as second reader or refuter"
      case $st in done|review) grep -qE '^probes: *none' "$t" && p "high-risk task verified without refute probes";; esac
    elif is_floor "$t"; then
      has_reader "$t" || p "floor task without a second reader in ## LOG"
    fi
    risks_of "$t" | grep -qiE 'data|migration' && { grep -qE '^rollback:' "$t" || p "data risk without a rollback: line in PLAN"; }
    [ $tf = 0 ] && echo "ok $s ($st)"
  done
  exit $fail ;;
*) sed -n '2,13p' "$0"; exit 1 ;;
esac
