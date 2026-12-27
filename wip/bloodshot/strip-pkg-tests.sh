rm -rf pkg/abi/export_tests pkg/math/tex pkg/ui/android pkg/ui/app pkg/ui/desktop pkg/ui/examples pkg/ui/inbox pkg/ui/ios pkg/ui/terminal pkg/ui/web
find pkg -name package.blood | while read -r m; do awk '
  { t = $0; sub(/^[[:space:]]+/, "", t)
    if (index(t, "Batch { name: \"tests\"") == 1) next
    if (index(t, "test_deps:") == 1) next
    line = $0
    gsub(/"[^"]*_tests\.blood",?[[:space:]]*/, "", line)
    gsub(/,[[:space:]]*\]/, "]", line)
    gsub(/,[[:space:]]*exclude:[[:space:]]*\[[[:space:]]*\]/, "", line)
    print line }' "$m" > "$m.tmp" && mv -f "$m.tmp" "$m"; done
