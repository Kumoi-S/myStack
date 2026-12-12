#!/usr/bin/env bash
# Feed a fixed Git inventory, clock and PR list to the actual audit and jq.
set -euo pipefail
audit=${1:?Pass the path to worktree-audit.sh}
command -v jq >/dev/null || { echo 'The audit tests require jq.' >&2; exit 1; }
export TZ=UTC
export root='/sample project'
case "$OSTYPE" in msys*|cygwin*) root='C:/sample project' ;; esac

date() {
    if [[ $1 == +%s ]]; then echo 1736121600  # 2025-01-06 UTC
    else command date "$@"; fi
}
du() {
    case "${!#}" in */app) echo 8M ;; *) echo 1M ;; esac
}
git() {
    local tree=main
    if [[ $1 == -C ]]; then tree=${2##*/}; shift 2; fi
    case "$1" in
        worktree)
            [[ $2 == list ]] || return 1
            for tree in main app app-2 'my docs' wip open draft unmerged partial $'bad\tpath'; do
                if [[ $tree == app-2 && ${short_list:-} == yes ]]; then break; fi
                printf 'worktree %s/%s\0HEAD abc\0branch refs/heads/%s\0\0' "$root" "$tree" "$tree"
            done ;;
        rev-parse) echo "$tree" ;;
        symbolic-ref) echo "$tree" ;;
        log) echo 1735603200 ;;
        merge-base) [[ $3 != unmerged ]] ;;
        status) if [[ $tree == wip ]]; then echo ' M file'; fi ;;
        show-ref) return 1 ;;
        *) return 1 ;;
    esac
}
origin() { return 1; }
gh() {
    echo '[{"number":1,"state":"CLOSED","headRefName":"open"},
           {"number":2,"state":"OPEN","headRefName":"open"},
           {"number":3,"state":"MERGED","headRefName":"draft"},
           {"number":4,"state":"DRAFT","headRefName":"draft"}]'
}
export -f date du git origin gh

run_audit() { bash "$audit" "$@" -b integration .; }
expect() {
    local key=$1 bucket=$2 coverage=${3:-} last=${4:-}
    awk -F '\t' -v key="$root/$key" -v bucket="$bucket" -v coverage="$coverage" -v last="$last" '
        $NF == key {
            count++
            if ($(NF-1) != bucket || (coverage && $(NF-2) != coverage) || (last && $(NF-3) != last)) bad=1
        }
        END { exit count != 1 || bad }
    ' <<<"$report" || { printf 'Expected %s\n%s\n' "$*" "$report" >&2; exit 1; }
}

# The first two matches are one second apart, on either side of five days.
activity() { printf '%s\t%s\t%s\n' "$root/$1" "$2" "$3"; }
report=$({
    activity app 1735689601 complete
    activity app-2 1735689600 complete
    activity 'my docs' - complete
    activity wip 1736121600 complete
    activity open 1736121600 incomplete
    activity unmerged - complete
    activity partial 1736035200 incomplete
} | run_audit --activity)
[[ $(head -1 <<<"$report") == '# base: integration' ]]
[[ $(awk -F '\t' 'NR==3 { print $NF } END { if (NR!=10) print "bad count" }' <<<"$report") == "$root/app" ]]
expect app verify-recent-chat complete 2025-01-01
expect app-2 safe complete 2025-01-01
expect 'my docs' safe complete
expect wip hold-wip
expect open hold-open-pr
expect draft hold-open-pr incomplete
expect unmerged review complete
expect partial verify-recent-chat incomplete 2025-01-05

report=$(run_audit </dev/null)
expect app review incomplete
expect wip hold-wip
expect open hold-open-pr

export short_list=yes
for stamp in 0 1736121601 1735689600.0000001 1e3 -1 ' ' '"1735689600"' ''; do
    report=$(activity app "$stamp" complete | run_audit --activity)
    expect app review incomplete
done
for feed in '' '{}' "$(activity app-2 - complete)" "$(activity app - unknown)" \
    "$(activity app 1735689600 incomplete)" "$(activity app - incomplete)"$'\tcomplete' \
    "$root/app"$'\tcomplete' "$(activity app - complete)"$'\n'"$(activity app - complete)"; do
    report=$(run_audit --activity <<<"$feed")
    expect app review incomplete
done

# Bad or repeated input can only reduce confidence. Keep a known recent match.
for extra in '{}' "$(activity app 1735689600 complete)" "$(activity app invalid complete)"; do
    report=$({ activity app 1736035200 complete; printf '%s\n' "$extra"; } | run_audit --activity)
    expect app verify-recent-chat incomplete 2025-01-05
done
echo 'Worktree audit checks passed.'
