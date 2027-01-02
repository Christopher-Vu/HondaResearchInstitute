# farm.sh REPO PLANT: a tree of links to REPO, with real copies of the files that errors are planted in. gaps/ is left out.
set -e
R=$1; P=$2
link_all(){ src=$1; dst=$2; mkdir -p "$dst"; for e in "$src"/* "$src"/.[!.]*; do [ -e "$e" ] || continue; b=$(basename "$e"); [ "$src/$b" = "$R/gaps" ] && continue; ln -s "$e" "$dst/$b"; done; }
unshadow(){ rel=$1; rm "$P/$rel"; link_all "$R/$rel" "$P/$rel"; }
link_all "$R" "$P"
for d in results results/h21 docs docs/mock-paper docs/mock-paper/neurips tests; do unshadow $d; done
for d in results/h21/d80-what-a-stranger-can-recompute results/h21/d81-false-winners-on-digits; do rm "$P/$d"; cp -R "$R/$d" "$P/$d"; done
for f in tests/test_d80_what_a_stranger_can_recompute.py tests/test_d81_false_winners_on_digits.py docs/mock-paper/neurips/main.tex; do rm "$P/$f"; cp "$R/$f" "$P/$f"; done
