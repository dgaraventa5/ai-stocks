# GitHub's API answers 502/504 now and then, and each one used to fail a whole
# refresh. Source this to retry every gh call. Use `command gh` where failing
# is an expected answer.
gh() {
  local rc=0 try
  for try in 1 2 3 4; do
    command gh "$@" && return 0
    rc=$?
    [ "$try" -lt 4 ] && sleep $((try * 10))
  done
  return $rc
}
