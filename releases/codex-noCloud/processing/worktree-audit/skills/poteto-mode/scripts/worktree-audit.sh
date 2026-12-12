#!/usr/bin/env bash
# Report linked worktrees by size. Each bucket is advice only.
#
# Usage: worktree-audit.sh [--activity] [-b|--base <ref>] [repo-path]
#   --activity reads TSV from stdin without a header. Each row has the exact
#   Git path, last_ts (positive Unix seconds or -) and coverage (complete
#   or incomplete). Without activity, coverage is incomplete.
#   repo-path defaults to the current repo.
#   -b sets the ref the MERGED column checks against (e.g. origin/integration).
#   Without it the base is origin/HEAD, then origin/main, then origin/master.
#   origin/HEAD is the remote's default branch, not necessarily the branch PRs
#   merge into; pass -b when they differ.
set -u

base=""
read_activity=no
while [ $# -gt 0 ]; do
	case "$1" in
	--activity) read_activity=yes; shift ;;
	-b|--base) [ $# -ge 2 ] || { echo "error: $1 needs a ref" >&2; exit 2; }; base="$2"; shift 2 ;;
	-h|--help) sed -n '2,/^set -u/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
	-*) echo "error: unknown option: $1" >&2; exit 2 ;;
	*) break ;;
	esac
done

repo="${1:-$(git rev-parse --show-toplevel 2>/dev/null)}"
[ -z "$repo" ] && { echo "not in a git repo; pass a repo path" >&2; exit 1; }
cd "$repo" || exit 1
git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repo: $repo" >&2; exit 1; }

now=$(date +%s)

if [ -z "$base" ]; then
	for cand in "$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null)" origin/main origin/master; do
		[ -n "$cand" ] && git rev-parse --verify --quiet "$cand^{commit}" >/dev/null && { base="$cand"; break; }
	done
	[ -z "$base" ] && { echo "error: no base ref (origin/HEAD, origin/main, origin/master all missing); pass -b <ref>" >&2; exit 1; }
	echo "warn: no -b given; MERGED checks against $base" >&2
fi

# The base drives the merge check. The fetch is best-effort (stale is fine for
# a first pass) and runs before the check, since -b may name a branch not
# fetched yet. The explicit refspec creates it even in a single-branch clone.
case "$base" in
origin/*) git fetch origin "+refs/heads/${base#origin/}:refs/remotes/$base" --quiet 2>/dev/null \
	|| echo "warn: could not fetch $base; merged column may be stale" >&2 ;;
esac
git rev-parse --verify --quiet "$base^{commit}" >/dev/null 2>&1 || { echo "error: base ref not found: $base" >&2; exit 1; }

# Use the local date on both GNU and BSD systems.
if date -d '@0' >/dev/null 2>&1; then
	fmt_day() { date -d "@$1" '+%Y-%m-%d'; }
else
	fmt_day() { date -r "$1" '+%Y-%m-%d'; }
fi

# PR state by branch, fetched once as [{number, state, head}] with a lowercase
# state. Origin when its CLI can read this repo's PRs, otherwise gh. Empty when
# neither can.
prs=$(mktemp)
if command -v origin >/dev/null 2>&1 \
	&& raw=$(origin pr list --author "@me" --state all --limit 1000 \
		--json number,status,headRef 2>/dev/null); then
	printf '%s' "$raw" | jq '[.[] | {number, state: (.status | ascii_downcase), head: .headRef}]' > "$prs" 2>/dev/null
elif raw=$(gh pr list --author "@me" --state all --limit 1000 \
	--json number,state,headRefName 2>/dev/null); then
	printf '%s' "$raw" | jq '[.[] | {number, state: (.state | ascii_downcase), head: .headRefName}]' > "$prs" 2>/dev/null
fi
[ -s "$prs" ] || echo "[]" > "$prs"

echo "# base: $base"
printf "SIZE\tAGE\tMERGED\tDIRTY\tREMOTE\tPR\tLAST_CHAT\tCOVERAGE\tBUCKET\tWORKTREE\n"

# Send Git paths first, then a blank line and the activity rows.
{
	main=yes
	git worktree list --porcelain -z | while IFS= read -r -d '' field; do
		[[ "$field" == "worktree "* ]] || continue
		if [ "$main" = yes ]; then main=no; continue; fi
		wt=${field#worktree }
		if [[ "$wt" == *[$'\t\r\n']* ]]; then
			printf 'warn: skipping path that cannot fit in TSV: %q\n' "$wt" >&2
			continue
		fi
		printf '%s\n' "$wt"
	done
	printf '\n'
	if [ "$read_activity" = yes ]; then cat; fi
} | LC_ALL=C awk -F '\t' -v now="$now" '
	!activity && $0 == "" { activity = 1; next }
	!activity { count[$0] = 0; next }
	{ sub(/\r$/, "") }
	!($1 in count) { unknown = 1; next }
	{
		count[$1]++
		valid = $2 ~ /^[0-9]+$/ && $2 + 0 > 0 && $2 + 0 <= now
		if (valid && $2 + 0 > latest[$1]) latest[$1] = $2 + 0
		complete[$1] = NF == 3 && (valid || $2 == "-") && $3 == "complete"
	}
	END {
		for (path in count) {
			ok = !unknown && count[path] == 1 && complete[path]
			printf "%s\t%.0f\t%s\n", path, latest[path] + 0, (ok ? "complete" : "incomplete")
		}
	}
' | while IFS=$'\t' read -r wt last_ts coverage; do

	size=$(du -sh "$wt" 2>/dev/null | awk '{print $1}')
	head=$(git -C "$wt" rev-parse HEAD 2>/dev/null)
	head_ts=$(git -C "$wt" log -1 --format='%ct' HEAD 2>/dev/null || echo 0)
	age=$([ "$head_ts" -gt 0 ] 2>/dev/null && echo "$(( (now - head_ts) / 86400 ))d" || echo "?")

	# Squash-merged branches are not ancestors of the base, so PR state is the
	# real signal; merge-base only catches fast-forward/rebase merges.
	git merge-base --is-ancestor "$head" "$base" 2>/dev/null && merged=YES || merged=no

	# Distinguish real WIP (tracked edits) from disposable untracked scratch.
	porcelain=$(git -C "$wt" status --porcelain 2>/dev/null)
	if [ -z "$porcelain" ]; then dirty=clean
	elif printf '%s\n' "$porcelain" | grep -qv '^??'; then
		dirty="wip:$(printf '%s\n' "$porcelain" | grep -cv '^??')"
	else dirty="scratch:$(printf '%s\n' "$porcelain" | grep -c '^??')"; fi

	branch=$(git -C "$wt" symbolic-ref --quiet --short HEAD 2>/dev/null || echo "")
	if [ -z "$branch" ]; then remote=detached
	elif git -C "$wt" show-ref --verify --quiet "refs/remotes/origin/$branch"; then
		[ "$(git -C "$wt" rev-parse "origin/$branch" 2>/dev/null)" = "$head" ] \
			&& remote=pushed \
			|| remote="ahead$(git -C "$wt" rev-list --count "origin/$branch..HEAD" 2>/dev/null)"
	else remote=no-remote; fi

	# Keep MSYS from rewriting keys. jq -j avoids a trailing CR from jq.exe.
	pr=$([ -n "$branch" ] && MSYS2_ARG_CONV_EXCL='*' jq -j --arg b "$branch" '
		map(select(.head == $b))
		| (map(select(.state == "open" or .state == "draft"))[0] // .[0] // empty)
		| "#\(.number)/\(.state)"' < "$prs" 2>/dev/null)
	[ -z "$pr" ] && pr="-"

	last="-"
	if [ "$last_ts" -gt 0 ]; then last=$(fmt_day "$last_ts"); fi

	case "$dirty" in wip:*) bucket=hold-wip ;; *)
		case "$pr" in */open|*/draft) bucket=hold-open-pr ;; *)
			if (( last_ts > 0 && now - last_ts < 5 * 86400 )); then bucket=verify-recent-chat
			elif [ "$coverage" != complete ]; then bucket=review
			elif [ "$merged" = YES ] || [ "$pr" != "-" ]; then bucket=safe
			else bucket=review; fi ;;
		esac ;;
	esac

	printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" \
		"$size" "$age" "$merged" "$dirty" "$remote" "$pr" "$last" "$coverage" "$bucket" "$wt"
done | sort -t$'\t' -k1,1 -rh

rm -f "$prs"
