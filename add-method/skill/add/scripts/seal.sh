#!/bin/sh
# seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
#
#   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
#   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
#   sh seal.sh check    <slug>
#   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
#   sh seal.sh feedback <slug> accept|again <person> '<words>'   # a person's answer to a proven try
#   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
#   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
#
# Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
# survive a squash merge once pushed. A directory named as a check file seals every file in it.
# SEAL_TRAILERS (lines) is appended to every commit made here. Exit codes: 0 ok · 1 usage · 2 refused · 3 seal broken.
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
tree() { git -c core.quotepath=off ls-tree -r --name-only "$@"; }
count_in() {  # $1 commit $2 path
  git show "$1:$2" 2>/dev/null | grep -vE '^[[:space:]]*(#|//)' | grep -cE 'assert|expect\(|should|\.to[A-Z(]|t\.(Error|Fatal)|require\.'
}
asserts() {  # $1 commit, rest: paths
  c=$1; shift; [ $# -gt 0 ] || { echo 0; return; }
  tree "$c" -- "$@" | { n=0
    while IFS= read -r f; do
      case $f in .add/tasks/*) continue;; esac
      n=$((n + $(count_in "$c" "$f")))
    done
    echo "$n"; }
}
dir_loosening() {  # $1 old $2 new $3 slug → each file of a sealed directory that went away or lost assertions
  seal_list "$1" "$3" | while IFS= read -r d; do
    [ "$(git cat-file -t "$1:$d" 2>/dev/null)" = tree ] || continue
    tree "$1" -- "$d" | while IFS= read -r f; do
      if ! git cat-file -e "$2:$f" 2>/dev/null; then echo "removed $f"
      elif [ "$(count_in "$2" "$f")" -lt "$(count_in "$1" "$f")" ]; then echo "fewer assertions in $f"
      fi
    done
  done
}
BUILD_OUTPUT='(^|/)(__pycache__|\.pytest_cache|\.lake)/|\.pyc$'
# A sealed directory is compared file by file with its bytes on disk: ignore rules and index flags hide nothing.
snapshot() {  # $1 commit $2 dir → "<blob> <path>" as committed
  git -c core.quotepath=off ls-tree -r "$1" -- "$2" | awk -F'\t' '{split($1,m," "); print m[3] " " $2}' | grep -vE "$BUILD_OUTPUT" | LC_ALL=C sort
}
on_disk() {  # $1 dir → the same for the working tree; a symlink never matches
  find "$1" \( -name .lake -o -name __pycache__ -o -name .pytest_cache \) -prune -o \( -type f -o -type l \) ! -name '*.pyc' -print |
    while IFS= read -r f; do
      if [ -L "$f" ]; then echo "symlink $f"; else echo "$(git hash-object -- "$f") $f"; fi
    done | LC_ALL=C sort
}
dir_intact() {  # $1 sealed commit $2 verify commit or empty $3 dir
  want=$(snapshot "$1" "$3")
  if [ -n "$2" ]; then [ "$want" = "$(snapshot "$2" "$3")" ]; else
    [ ! -L "$3" ] && [ -d "$3" ] && [ "$want" = "$(on_disk "$3")" ]; fi
}

check_ids() {  # $1 commit $2 task path → sorted check ids in ## CHECKS
  git show "$1:$2" 2>/dev/null | awk '/^## CHECKS/{on=1;next} /^## /{on=0} on && /^- C[0-9]+/{sub(/^- /,"");print $1}' | sort -u
}

run_red() {  # $1 check cmd $2 out file $3 label → 0 when red for the right reason
  { echo "### $3 · $(date -u +%Y-%m-%dT%H:%M:%SZ)"; printf 'cmd: %s\n' "$1"; sh -c "$1" 2>&1; echo "### exit $?"; } >>"$2"
  rc=$(tail -1 "$2" | awk '{print $3}')
  [ "$rc" = 0 ] && return 2
  case $rc in 4|5|126|127) return 4;; esac   # usage error · no tests collected · not executable · not found
  tail -n 200 "$2" | grep -qE "ImportError|ModuleNotFoundError|SyntaxError|IndentationError|Cannot find module|ERR_MODULE_NOT_FOUND|error TS[0-9]+|undefined: |cannot find package|no required module" && return 3
  return 0
}

commit() {  # $1 message $2 optional body
  set -- -m "$1" ${2:+-m "$2"}
  [ -z "${SEAL_TRAILERS:-}" ] || set -- "$@" -m "$SEAL_TRAILERS"
  git commit -q "$@"
}
plain_path() {  # $1 a file or directory to seal → relative to the repo root, one spelling
  q=$1
  case $q in /*) q=${q#"$(pwd -P)/"}; case $q in /*) q=${q#"$PWD/"};; esac;; esac
  q=$(printf '%s' "$q" | sed -e 's#//*#/#g' -e ':a' -e 's#^\./##' -e 'ta' -e 's#/\./#/#g' -e 's#/$##')
  case /$q/ in //*|*/../*|*/./*) die 1 "seal files or a proof or test directory inside the repo, not $1";; esac
  case $q in .add) die 1 "seal files or a proof or test directory, not $1";; esac
  [ -L "$q" ] && die 1 "$1 is a symlink: seal what it points to"
  [ -d "$q" ] && [ -n "$(find "$q" -type l -print | head -1)" ] && die 1 "$1 holds a symlink: a sealed directory cannot"
  echo "$q"
}

set_status() {  # $1 file $2 from-regex $3 to
  awk -v f="$2" -v t="$3" 'BEGIN{done=0} !done && $0 ~ "^status: *(" f ")[ \t\r]*(#.*)?$" {print "status: " t; done=1; next} {print}' "$1" >"$1.tmp" && mv "$1.tmp" "$1"
}

risks_of() {  # the risks: value, written inline or as a block list
  awk '!f && /^risks:/{sub(/[ \t]#.*$/,""); v=$0; f=1; next} f && /^[ \t]*- /{v=v " " $0; next} f{exit} END{print v}' "$1"
}
high_risk() { risks_of "$1" | grep -qiE 'secur|auth|privacy|injection|secret|data[ _-]*loss|migrat|money|payment|billing'; }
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
not_feedback() { grep -vE '^try [0-9]+ · ' "$1"; }   # a person's quoted words are not a reader line
has_reader() { not_feedback "$1" | grep -qiE 'second reader \('; }
human_reader() {  # one line, "second reader (human: <name>): <finding>"; a placeholder or a proxy is no one
  grep -iE '^(- )?(second reader|refuter) \(human: *[^)< ][^)<]*\): *[^ <]' "$1" |
    grep -viE '\(human: *(the )?(name|your name|tbd|n/?a|-+|user|the user|human|me|owner|reviewer|bot|nobody|subagent|gpt|sonnet|opus|claude|claudecode|claude code|claude[- ]ai|claude[- ](code[- ])?(sonnet|opus|haiku|fable)[-. 0-9]*|ai|assistant|model|the model|llm|orchestrator|coordinator|yes|auto|[^)]*delegate) *[0-9.]*\)' |
    grep -qviE '\(human:([^)]*[^a-z])?(proxy|agent|self|none)([^a-z][^)]*)?\)'
}
one_line() { case $1 in *"
"*) die 1 "one line only: $2";; esac; }
person() { printf 'second reader (human: %s): x\n' "$1" | human_reader -; }   # is this approver a named person?
new_review() {  # $1 commit $2 task → a person's review line that was not there before that commit
  old=$(mktemp); git show "$1~1:$2" 2>/dev/null >"$old"
  now=$(mktemp); grep -vxF -f "$old" "$2" >"$now"; human_reader "$now"; r=$?; rm -f "$old" "$now"; return $r
}
sealed_cmd() {  # $1 red file → the check command of the last seal point
  awk '/^### (freeze|refreeze)/{getline; if (sub(/^cmd: /,"")) c=$0} END{print c}' "$1" 2>/dev/null
}
gates() {  # the gates: list in the committed PROJECT.md, one command a line; anything unread is an error
  git show HEAD:./.add/PROJECT.md 2>/dev/null | awk '
    NR>1 && /^---[ \t]*$/ {exit}
    /^gates:/ {v=$0; sub(/^gates:/,"",v); sub(/[ \t]+#.*$/,"",v); gsub(/[ \t]/,"",v); if (v!="" && v!="[]") exit 3; on=(v==""); next}
    !on {next}
    /^[ \t]*(#.*)?$/ {next}
    /^[ \t]*- / {sub(/^[ \t]*- */,""); if ($0 ~ /^".*"$/ || $0 ~ /^\047.*\047$/) $0=substr($0,2,length($0)-2); print; next}
    /^[^ \t-]/ {on=0; next}
    {exit 3}'
}
place() {  # $1 block file $2 task → at the end of ## EVIDENCE
  awk -v bf="$1" 'function put(){while((getline l < bf)>0) print l} /^## /{if(on){put(); on=0}} {print} /^## EVIDENCE/{on=1} END{if(on) put()}' "$2" >"$2.tmp" && mv "$2.tmp" "$2"
}
unprove() {  # drop the recorded proof, and only what is between its markers
  awk '$0=="<!-- proof -->"{skip=1;next} skip && $0=="<!-- /proof -->"{skip=0;next} !skip' "$1" >"$1.tmp" && mv "$1.tmp" "$1"
}
uncommitted() {  # anything the commit does not hold: ignore rules outside the repo's .gitignore files do not count
  git ls-files -v | grep '^[a-z]' | sed 's/^/assume-unchanged: /'
  git ls-files -v | sed -n 's/^S //p' | while IFS= read -r f; do [ ! -e "$f" ] || echo "skip-worktree: $f"; done   # sparse files are absent
  git status --porcelain -uno -- ':/' ':(exclude).add'
  git -c core.excludesFile=/dev/null ls-files --others --exclude-per-directory=.gitignore -- ':/' ':(exclude).add' |
    grep -vE '(^|/)(__pycache__|\.pytest_cache)/|\.pyc$'
}
seal_list() { git show "$1:.add/tasks/$2.seal" 2>/dev/null; }   # the sealed paths as signed at a commit
verify_commit() {  # $1 slug
  git rev-parse -q --verify "refs/tags/add/$1/verify^{commit}" 2>/dev/null ||
    git log --format='%H%x09%s' | awk -F'\t' -v p="verify($1)" 'index($2,p)==1{print $1; exit}'
}
resealed() {  # $1 slug $2 verify commit $3 path → 0 when only other tasks' seals changed it since
  git diff --quiet HEAD -- "$3" || return 1
  subjects=$(git log --format=%s "$2..HEAD" -- "$3")
  [ -n "$subjects" ] || return 1
  ! echo "$subjects" | grep -vE '^(re)?freeze\(' | grep -q . &&
    ! echo "$subjects" | grep -qE "^(re)?freeze\($1\)"
}

# Tries: `tries:` in PROJECT.md is copied into the freeze commit, so a later edit cannot lift it.
# A try is one proof a person answered. Each answer is a try(<slug>) commit and an add/<slug>/try-<n> tag.
project_tries() {  # the committed PROJECT.md, so an uncommitted edit cannot lift the limit
  { git show HEAD:./.add/PROJECT.md 2>/dev/null || cat .add/PROJECT.md 2>/dev/null; } | tr -d '\r' | awk 'NR>1 && /^---[ \t]*$/{exit} /^tries:/{sub(/^tries:/,""); sub(/#.*/,""); gsub(/[ \t]/,""); print ($0=="" ? "?" : $0); exit}'
}
tries_of() {  # $1 slug → the limit fixed at freeze, empty when the task has none
  f=$(point_commit "$1" freeze 2>/dev/null); [ -n "$f" ] && git log -1 --format=%B "$f" | sed -n 's/^Tries: *//p' | head -1
}
try_list() {  # $1 slug → "<n> accept|again <sha>", oldest first
  { git log --format=%s
    for tg in $(git tag -l "add/$1/try-*"); do git log -1 --format=%s "$tg"; done
  } | awk -v p="try($1): " 'index($0,p)==1 {print substr($0, length(p)+1)}' | sed 's/ @/ /' | sort -u -k1,1n -k2
}
proof_sha() { sed -n 's/^proved: \([0-9a-f][0-9a-f]*\) .*/\1/p' "$1" 2>/dev/null | tail -1; }
code_paths() {  # $1 task → what a person accepts: its scope: and sealed files; the whole tree when none is named
  { awk '/^---[ \t\r]*$/{if(++n==2)exit} /^scope:/{sub(/^scope: */,"");sub(/[ \t]#.*$/,"");gsub(/[][\r]/,"");gsub(/, */,"\n");print;g=1;next} g && /^  *- /{sub(/^  *- */,"");sub(/\r$/,"");print;next} {g=0}' "$1"
    sed "s/\r\$//" ".add/tasks/$(basename "$1" .md).seal" 2>/dev/null
  } | grep -v '^\.add/' | grep . | sort -u
}
same_code() (  # $1 commit $2 commit $3 task → the code this task owns is the same in both
  set -f; IFS='
'
  set -- "$1" "$2" $(code_paths "$3")
  x=$1 y=$2; shift 2; [ $# -gt 0 ] || set -- . ':(exclude).add'
  git diff --quiet "$x" "$y" -- "$@" 2>/dev/null
)
named() {  # $1 task $2 try number $3 answer → the LOG holds that answer under a person's name
  w=$(sed -n "s/^try $2 · $3 (human: \(.*\)) · [0-9a-f]*:.*/\1/p" "$1" | tail -1); [ -n "$w" ] && person "$w"
}
accepted() {  # $1 slug $2 task → 0 when the latest try was accepted and neither contract nor code changed since
  set -- "$(try_list "$1" | tail -1)" "$2" "$1"
  case $1 in *" accept "*) ;; *) return 1;; esac
  sha=${1##* }; seal=$(POINTS "$3" | tail -1)
  named "$2" "${1%% *}" accept && git merge-base --is-ancestor "$seal" "$sha" 2>/dev/null &&
    same_code "$sha" HEAD "$2" && [ -z "$(uncommitted)" ]
}

cmd=${1:-}; [ $# -gt 0 ] && shift
case $cmd in
freeze)
  [ $# -ge 3 ] || die 1 "usage: freeze <slug> '<check>' <check files...> [-- <stubs...>]"
  slug=$1 chk=$2; shift 2; t=$(task "$slug"); one_line "$chk" "the check command"
  [ -f "$t" ] || die 1 "$t not found"
  [ -n "$(point_commit "$slug" freeze 2>/dev/null)" ] && die 2 "$slug is already frozen: use refreeze"
  checks="" stubs="" side=c
  for a in "$@"; do
    if [ "$a" = -- ]; then side=s; elif [ $side = c ]; then a=$(plain_path "$a") || exit 1; checks="$checks $a"; else stubs="$stubs $a"; fi
  done
  for f in $checks $stubs; do [ -e "$f" ] || die 1 "$f not found"; done
  [ -n "$checks" ] || die 1 "name at least one check file"
  is_floor "$t" && ! has_reader "$t" &&
    die 2 "refused: floor task without a second reader. Reread it with the counter-lens, then log 'second reader (self): <what you found>' (or '(fresh subagent)') under ## LOG"
  tries=$(project_tries)
  case $tries in ""|1|2|3) ;; *) die 2 "refused: tries: in PROJECT.md must be 1, 2 or 3";; esac
  red=".add/tasks/$slug.red"; : >"$red"
  run_red "$chk" "$red" "freeze"; r=$?
  [ $r = 2 ] && { rm -f "$red"; die 2 "refused: the checks pass — a seal needs them red"; }
  [ $r = 3 ] && die 2 "refused: red on an import or syntax error, not on behavior (see $red)"
  [ $r = 4 ] && die 2 "refused: the check command did not run a check (see $red)"
  printf '%s\n' "$t" "$red" ".add/tasks/$slug.seal" $checks >".add/tasks/$slug.seal"
  set_status "$t" direction build
  goal=$(awk '/^goal:/{sub(/^goal: */,"");print;exit}' "$t")
  # shellcheck disable=SC2086
  git add "$t" "$red" ".add/tasks/$slug.seal" $checks $stubs &&
    git diff --cached --name-only --diff-filter=A | grep -E "$BUILD_OUTPUT" | while IFS= read -r f; do git rm -q --cached -- "$f"; done
  commit "freeze($slug): ${goal:-sealed}" "${tries:+Tries: $tries}" \
    && git tag "add/$slug/freeze" && echo "sealed $slug at $(git rev-parse --short HEAD)" ;;
refreeze)
  [ $# -ge 3 ] || die 1 "usage: refreeze <slug> '<check>' '<why>' [<check files>...] [--approved-by <name>]"
  slug=$1 chk=$2 why=$3; shift 3; t=$(task "$slug"); appr="" files=""
  one_line "$chk" "the check command"; one_line "$why" "the reason"
  while [ $# -gt 0 ]; do case $1 in --approved-by) appr=${2:-}; shift 2;; *) f=$(plain_path "$1") || exit 1; files="$files $f"; shift;; esac; done
  F=$(point_commit "$slug" freeze) || true; [ -n "${F:-}" ] || die 1 "$slug was never frozen"
  prev=$(POINTS "$slug" | tail -1); prev=${prev:-$F}
  seal=".add/tasks/$slug.seal"
  for f in "$t" ".add/tasks/$slug.red" "$seal" $files; do grep -qxF "$f" "$seal" 2>/dev/null || echo "$f" >>"$seal"; done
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
  lost=$(dir_loosening "$prev" "$tmpc" "$slug" | tr '\n' ' '); lost=${lost% }
  [ -n "$lost" ] && loose="${loose:+$loose; }$lost"
  [ -n "$loose" ] && [ -z "$appr" ] && { git reset -q; die 2 "refused: this refreeze loosens the seal ($loose); it needs --approved-by <the human who agreed>"; }
  # Re-prove red: the changed checks against the code as it was at the freeze.
  wt=$(mktemp -d); git worktree add -q --detach "$wt" "$F" || die 1 "cannot create a worktree at the freeze"
  for f in $files "$t"; do
    mkdir -p "$wt/$(dirname "$f")"
    if [ -d "$f" ]; then rm -rf "$wt/$f"; git -c core.quotepath=off ls-files -- "$f" | while IFS= read -r q; do mkdir -p "$wt/$(dirname "$q")"; cp "$q" "$wt/$q" || exit 1; done || die 1 "cannot copy $f to the freeze worktree"
    else cp "$f" "$wt/$f"; fi
  done
  red="$PWD/.add/tasks/$slug.red"; ( cd "$wt" && run_red "$chk" "$red" "refreeze: $why (on the freeze's code)" ); r=$?
  git worktree remove --force "$wt"
  [ $r = 2 ] && { git reset -q; die 2 "refused: the changed checks pass on the pre-build code — they prove nothing"; }
  [ $r = 3 ] && { git reset -q; die 2 "refused: red on an import or syntax error (see $red)"; }
  [ $r = 4 ] && { git reset -q; die 2 "refused: the check command did not run a check (see $red)"; }
  n=$(( $(POINTS "$slug" | wc -l) ))
  one_line "$appr" "the approver"
  msg="refreeze($slug): $why"; [ -n "$loose" ] && msg="$msg

Loosened: $loose
Approved-by: $appr"
  git add "$red" && commit "$msg" && git tag "add/$slug/refreeze-$n" && echo "refrozen $slug ($n)" ;;
check)
  [ $# -eq 1 ] || die 1 "usage: check <slug>"
  slug=$1; t=$(task "$slug"); seal=".add/tasks/$slug.seal"; bad=0
  F=$(point_commit "$slug" freeze) || true; [ -n "${F:-}" ] || die 3 "no freeze for $slug"
  [ -s ".add/tasks/$slug.red" ] || { echo "MISSING .add/tasks/$slug.red"; bad=1; }
  L=$(POINTS "$slug" | tail -1); L=${L:-$F}
  [ -f "$seal" ] || die 3 "no $seal (frozen before seal.sh?)"
  # Verified (done/review) after the last seal point: the seal held from freeze to verify. Later
  # tasks may change these checks, so compare at the verify commit, not at HEAD.
  V=$(verify_commit "$slug")
  if [ -n "$V" ] && [ -z "${SEAL_HEAD:-}" ] && git merge-base --is-ancestor "$L" "$V" 2>/dev/null &&
     git show "$V:$t" 2>/dev/null | grep -qE '^status: *done'; then at=$V; else at=; fi
  # In an audit of a branch (SEAL_BASE), a task verified on that branch must still hold at HEAD.
  strict=""
  [ -n "$at" ] && [ -n "${SEAL_BASE:-}" ] && ! git merge-base --is-ancestor "$V" "$SEAL_BASE" && { strict=$V; at=; }
  [ "$(git log --format=%s | awk -v p="freeze($slug)" 'index($0,p)==1' | wc -l)" -le 1 ] ||
    { echo "FORGED a second freeze($slug) commit"; bad=1; }
  # A seal tag must sit on its own seal commit: a moved tag signs nothing.
  for c in $(POINTS "$slug"); do
    git log -1 --format=%s "$c" | grep -qE "^(re)?freeze\\($slug\\)" || { echo "FORGED a seal point that is not a seal commit"; bad=1; }
  done
  first=$(git log --reverse --format='%H%x09%s' | awk -F'\t' -v p="freeze($slug)" 'index($2,p)==1{print $1; exit}')
  [ -z "$first" ] || [ "$first" = "$F" ] || { echo "FORGED the freeze tag was moved"; bad=1; }
  # The list is read from the signed commits, never from the working tree.
  for p in $( { seal_list "$F" "$slug"; seal_list "$L" "$slug"; } | sort -u ); do
    if [ "$p" = "$t" ]; then
      if [ -n "$at" ]; then now=$(git show "$at:$p" | norm_task); else now=$(norm_task <"$p"); fi
      [ "$(git show "$L:$p" 2>/dev/null | norm_task)" = "$now" ] && continue
    else
      if [ "$(git cat-file -t "$L:$p" 2>/dev/null)" = tree ]; then dir_intact "$L" "$at" "$p" && continue
      else git diff --quiet "$L" $at -- "$p" 2>/dev/null && continue; fi
    fi
    [ -n "$strict" ] && resealed "$slug" "$strict" "$p" && continue
    # The base branch changed it after the seal, and this branch holds exactly the base's copy.
    [ -n "${SEAL_BASE:-}" ] && [ -n "$(git log --format=%h "$L..$SEAL_BASE" -- "$p")" ] &&
      git diff --quiet "$SEAL_BASE" -- "$p" && continue
    echo "CHANGED $p (outside a refreeze)"; bad=1
  done
  # Every later seal point must show its own red run, and may not drop anything unapproved.
  prev=$F
  for c in $(POINTS "$slug" | tail -n +2); do
    body=$(git log -1 --format=%B "$c")
    echo "REFREEZE $(git tag --points-at "$c" | grep "^add/$slug/refreeze" || git rev-parse --short "$c"): $(printf '%s\n' "$body" | head -1)"
    r0=$(git show "$prev:.add/tasks/$slug.red" 2>/dev/null | grep -c '^### refreeze')
    r1=$(git show "$c:.add/tasks/$slug.red" 2>/dev/null | grep -c '^### refreeze')
    [ "$r1" -gt "$r0" ] || { echo "  FORGED no red run for this refreeze"; bad=1; }
    i0=$(mktemp); i1=$(mktemp)
    check_ids "$prev" "$t" >"$i0"; check_ids "$c" "$t" >"$i1"; gone=$(comm -23 "$i0" "$i1")
    seal_list "$prev" "$slug" | sort -u >"$i0"; seal_list "$c" "$slug" | sort -u >"$i1"
    gone="$gone$(comm -23 "$i0" "$i1")"; rm -f "$i0" "$i1"
    # shellcheck disable=SC2046
    [ "$(asserts "$c" $(seal_list "$prev" "$slug"))" -lt "$(asserts "$prev" $(seal_list "$prev" "$slug"))" ] && gone="$gone assertions"
    gone="$gone$(dir_loosening "$prev" "$c" "$slug")"
    if printf '%s\n' "$body" | grep -q '^Loosened:' || [ -n "$gone" ]; then
      printf '%s\n' "$body" | grep -q '^Approved-by: .' || { echo "  LOOSENED WITHOUT APPROVAL"; bad=1; }
      echo "  $(printf '%s\n' "$body" | grep -E '^(Loosened|Approved-by):' | tr '\n' ' ')"
    fi
    prev=$c
  done
  [ $bad = 0 ] && echo "seal intact: $slug (freeze $(git rev-parse --short "$F"), last seal point $(git rev-parse --short "$L"))"
  exit $((bad * 3)) ;;
prove)
  [ $# -ge 1 ] || die 1 "usage: prove <slug> ['<cmd>'...]"
  slug=$1; shift; t=$(task "$slug")
  grep -q '^## EVIDENCE' "$t" 2>/dev/null || die 1 "$t has no ## EVIDENCE section"
  limit=$(tries_of "$slug")
  if [ -n "$limit" ] && [ "$(try_list "$slug" | wc -l)" -ge "$limit" ] && ! accepted "$slug" "$t"; then
    die 2 "refused: all $limit tries are used; stop and report what still fails"
  fi
  unprove "$t"   # a run that fails must not leave an older pass looking current
  mark=$(mktemp); printf '<!-- proof -->\nprove refused: no proof of this task yet\n<!-- /proof -->\n' >"$mark"; place "$mark" "$t"   # stays until a run succeeds
  clean() { d=$(uncommitted); [ -z "$d" ] || { printf '%s\n' "$d" | head -10 >&2; die 2 "refused: commit first ($1); a proof is about a commit"; }; }
  clean "before the run"
  head=$(git rev-parse HEAD)
  [ -z "$(git status --porcelain -- .add/PROJECT.md 2>/dev/null)" ] || die 2 "refused: commit .add/PROJECT.md first; its gates are read from the commit"
  sealed=$(SEAL_BASE= SEAL_HEAD=1 sh "$0" check "$slug") || { printf '%s\n' "$sealed"; die 3 "the seal is broken"; }
  gl=$(mktemp); gates >"$gl" || { rm -f "$gl"; die 2 "refused: cannot read every entry of gates: in PROJECT.md (use '- <command>' lines)"; }
  own=$(sealed_cmd ".add/tasks/$slug.red")
  if [ -n "$own" ]; then
    n=$#; while [ $n -gt 0 ]; do a=$1; shift; [ "$a" = "$own" ] || set -- "$@" "$a"; n=$((n - 1)); done
    set -- "$own" "$@"
  fi
  [ $# -gt 0 ] || die 1 "no check command recorded: name it"
  for c in "$@"; do one_line "$c" "a command"; done
  block=$(mktemp)
  printf '<!-- proof -->\nproved: %s · %s\n' "$(git rev-parse --short HEAD)" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$block"
  printf '%s\n' "$sealed" | sed 's/^ *//; s/^seal intact:/seal: intact/; s/^/  /' >>"$block"
  run() {  # $1 label $2 command
    o=$(sh -c "$2" </dev/null 2>&1); rc=$?
    last=$(printf '%s\n' "$o" | grep -v '^[[:space:]]*$' | tail -1 | cut -c1-160)
    printf '  %s`%s` → exit %s · %s\n' "$1" "$2" "$rc" "$last" >>"$block"
    [ $rc = 0 ] || { printf '%s\n' "$o" | tail -30; rm -f "$block" "$gl"; die 2 "refused: $1$2 exited $rc"; }
  }
  for c in "$@"; do run "" "$c"; done
  while IFS= read -r g; do [ -z "$g" ] || run "gate " "$g"; done <"$gl"
  [ -s "$gl" ] || echo "  gates: none declared" >>"$block"
  echo '<!-- /proof -->' >>"$block"
  [ "$(git rev-parse HEAD)" = "$head" ] || die 2 "refused: a command moved HEAD"
  clean "a command changed it"
  unprove "$t"; place "$block" "$t"
  cat "$block"; rm -f "$block" "$gl" ;;
feedback)
  [ $# -eq 4 ] && [ -n "$4" ] || die 1 "usage: feedback <slug> accept|again <person> '<their words>'"
  slug=$1 answer=$2 who=$3 words=$4; t=$(task "$slug")
  case $answer in accept|again) ;; *) die 1 "the answer is accept or again";; esac
  one_line "$who" "the name"; one_line "$words" "the words"
  person "$who" || die 2 "refused: feedback comes from a named person, not '$who'; never write it for them"
  [ -n "$(point_commit "$slug" freeze 2>/dev/null)" ] || die 1 "$slug was never frozen"
  d=$(uncommitted); [ -z "$d" ] || die 2 "refused: commit first; feedback is about a commit"
  sha=$(proof_sha "$t")
  { [ -n "$sha" ] && ! grep -q '^prove refused:' "$t" && same_code "$sha" HEAD "$t"; } || die 2 "refused: feedback answers a proven try; run prove on this code first"
  limit=$(tries_of "$slug"); n=$(try_list "$slug" | wc -l); n=$((n + 1))
  last=$(try_list "$slug" | tail -1)
  [ -z "$last" ] || ! same_code "${last##* }" "$sha" "$t" || ! git merge-base --is-ancestor "$(POINTS "$slug" | tail -1)" "${last##* }" 2>/dev/null || die 2 "refused: this try already has its answer"
  [ -z "$limit" ] || [ "$n" -le "$limit" ] || die 2 "refused: all $limit tries are used; stop and report what still fails"
  line=$(mktemp); printf 'try %s · %s (human: %s) · %s: %s\n' "$n" "$answer" "$who" "$sha" "$words" >"$line"
  grep -q '^## LOG' "$t" || printf '\n## LOG\n' >>"$t"
  awk -v lf="$line" 'function put(){while((getline l < lf)>0) print l} /^## /{if(on){put(); on=0}} {print} /^## LOG/{on=1} END{if(on) put()}' "$t" >"$t.tmp" && mv "$t.tmp" "$t"
  rm -f "$line"
  git add "$t" && commit "try($slug): $n $answer @$sha" && git tag -f "add/$slug/try-$n" >/dev/null || die 1 "cannot record the answer"
  echo "recorded try $n: $answer"
  if [ "$answer" = again ]; then
    if [ -n "$limit" ] && [ "$n" -ge "$limit" ]; then echo "that was try $n of $limit: stop, and report what still fails"
    else echo "make the feedback a rule and a check (refreeze), then build try $((n + 1))"; fi
  fi ;;
verify)
  [ $# -eq 2 ] || die 1 "usage: verify <slug> PASS|RISK-ACCEPTED|HARD-STOP"
  slug=$1 v=$2; t=$(task "$slug")
  sh "$0" check "$slug" >/dev/null || [ "$v" = HARD-STOP ] || die 3 "the seal is broken: run check; the verdict can only be HARD-STOP"
  [ "$v" = HARD-STOP ] || ! grep -q '^prove refused:' "$t" || die 2 "refused: the last prove failed; fix it and prove again"
  [ "$v" = HARD-STOP ] || [ -z "$(tries_of "$slug")" ] || accepted "$slug" "$t" ||
    die 2 "refused: no person accepted this try; ask for feedback, then: feedback $slug accept <name> '<words>'"
  grep -qE "^(- )?verdict: $v" "$t" || die 1 "write ## EVIDENCE with 'verdict: $v' first"
  case $v in PASS|RISK-ACCEPTED) set_status "$t" build done;; HARD-STOP) :;; *) die 1 "bad verdict $v";; esac
  git add "$t"; [ -d ".add/probes/$slug" ] && git add ".add/probes/$slug"
  commit "verify($slug): $v" && git tag -f "add/$slug/verify" >/dev/null && echo "verified $slug: $v" ;;
audit)
  fail=0; base=""
  if [ -n "${1:-}" ]; then
    base=$(git merge-base "$1" HEAD) || die 1 "no common history with $1"
    changed=$(git -c core.quotepath=off diff --name-only --no-renames "$base" HEAD)
    list=$(echo "$changed" | sed -n 's#^\.add/tasks/\([^/]*\)\.\(md\|seal\)$#\1#p')
    # An open task is audited when the branch touched any path it sealed.
    for s in $(git -c core.quotepath=off ls-tree --name-only "$base" .add/tasks/ | sed -n 's#^\.add/tasks/\(.*\)\.seal$#\1#p'); do
      git show "$base:$(task "$s")" 2>/dev/null | grep -qE '^status: *done' && continue
      for q in $(seal_list "$base" "$s"); do   # a sealed directory is touched by any path under it
        git diff --quiet "$base" HEAD -- "$q" || { list="$list $s"; break; }
      done
    done
  else
    list=$(ls .add/tasks/*.md .add/tasks/*.seal 2>/dev/null | sed 's#^\.add/tasks/##;s#\.[a-z]*$##')
  fi
  for s in $(echo "$list" | tr ' ' '\n' | sort -u); do
    t=$(task "$s"); tf=0; p() { echo "FAIL $s: $1"; tf=1; fail=1; }
    had=$(git log --format=%h ${base:+"$base..HEAD"} -- ".add/tasks/$s.seal" | head -1)
    [ -n "$base" ] && git cat-file -e "$base:.add/tasks/$s.seal" 2>/dev/null && had=base
    if [ ! -f "$t" ]; then [ -n "$had" ] && p "the task file was deleted"; continue; fi
    st=$(awk '/^status:/{print $2;exit}' "$t" | tr -d '\r')
    verdict=$(sed -n 's/^\(- \)\{0,1\}verdict: *\([A-Z-]*\).*/\2/p' "$t" | tail -1)
    if [ ! -f ".add/tasks/$s.seal" ]; then
      [ -n "$had" ] && { p "the .seal was deleted"; continue; }
      [ "$verdict" = HARD-STOP ] && { p "verdict HARD-STOP is open"; continue; }
      case $st in direction|dropped) continue;; esac
      if grep -qE '^kind: *explore' "$t"; then
        [ "$st" != done ] || case $verdict in PASS|RISK-ACCEPTED) ;; *) p "done without a PASS or RISK-ACCEPTED verdict";; esac
      elif [ -n "$base" ] && ! git cat-file -e "$base:$t" 2>/dev/null; then
        p "a new task with no .seal: seal it with seal.sh freeze"; continue
      fi
      [ $tf = 0 ] && echo "LEGACY $s (no .seal; not audited)"
      continue
    fi
    out=$(SEAL_BASE=$base sh "$0" check "$s" 2>&1) || p "seal: $(echo "$out" | grep -E 'CHANGED|MISSING|FORGED|LOOSENED|no ' | tr '\n' ';')"
    [ "$verdict" = HARD-STOP ] && p "verdict HARD-STOP is open"
    for c in $(POINTS "$s" | tail -n +2); do
      body=$(git log -1 --format=%B "$c")
      printf '%s\n' "$body" | grep -q '^Loosened:' || continue
      person "$(printf '%s\n' "$body" | sed -n '/^Loosened:/{n;s/^Approved-by: *//p;}' | tail -1)" || new_review "$c" "$t" ||
        p "a refreeze loosened the seal and no person approved it; a person reviews and logs 'second reader (human: <name>): <what they found>'"
    done
    if [ "$st" = done ]; then
      case $verdict in PASS|RISK-ACCEPTED) ;; *) p "done without a PASS or RISK-ACCEPTED verdict";; esac
      if [ -z "$base" ] || ! git show "$base:$t" 2>/dev/null | grep -qE '^status: *done'; then
        [ -n "$(verify_commit "$s")" ] || p "done without a verify($s) commit"
      fi
    fi
    limit=$(tries_of "$s")
    if [ "$st" = done ] && [ -n "$limit" ]; then
      [ "$(try_list "$s" | wc -l)" -le "$limit" ] || p "more than $limit tries"
      last=$(try_list "$s" | tail -1); V=$(verify_commit "$s")
      case $last in *" accept "*) [ -z "$V" ] || same_code "${last##* }" "$V" "$t" || p "the accept is for other code than was verified";;
        *) p "done but no person answered accept to the latest try";; esac
    fi
    # High risk (security, authorization, privacy, data loss, migration): one fresh subagent, as second
    # reader or as refuter, and refute probes. Any other floor or data task: a second reader line.
    if high_risk "$t"; then
      human_reader "$t" || not_feedback "$t" | grep -viE '(no|not a|without a) fresh' |
        grep -qiE '(second reader|refuter?)( *\(| *= *)[^.;)]{0,40}fresh[ -]([a-z-]+ )?subagent' ||
        p "high-risk task without a fresh subagent as second reader or refuter; no subagent tool? a person reviews and logs 'second reader (human: <name>): <what they found>'"
      case $st in done) grep -qE '^probes: *none' "$t" && p "high-risk task verified without refute probes";; esac
    elif is_floor "$t"; then
      has_reader "$t" || p "floor task without a second reader in ## LOG"
    fi
    risks_of "$t" | grep -qiE 'data|migration' && { grep -qE '^rollback:' "$t" || p "data risk without a rollback: line in PLAN"; }
    [ $tf = 0 ] && echo "ok $s ($st)"
  done
  exit $fail ;;
*) sed -n '2,13p' "$0"; exit 1 ;;
esac
