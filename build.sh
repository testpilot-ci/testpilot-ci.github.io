#!/usr/bin/env bash
# Builds the site into OUT. BINS is a folder holding one testpilot binary per
# release. The newest release becomes docs.html, and every older release
# whose help text differs from the one after it gets a page of its own.
# Releases with the same help text share a page and a line in the version
# menu, such as v0.1.0 to v0.1.1.
#
#   ./build.sh _site bins
set -euo pipefail
out=$1 bins=$2
site=${SITE_URL:-https://testpilot.ci}
tmp=$(mktemp -d) && trap 'rm -rf "$tmp"' EXIT

# render turns help text into HTML. Indented blocks become code, numbered
# blocks become lists, short lines on their own become headings, and the
# rest becomes paragraphs.
render() {
  awk -v RS= '
    function esc(s) { gsub(/&/, "\\&amp;", s); gsub(/</, "\\&lt;", s); gsub(/>/, "\\&gt;", s); return s }
    {
      n = split($0, l, "\n"); indented = 1; columns = 0
      for (i = 1; i <= n; i++) { if (l[i] !~ /^    /) indented = 0; if (l[i] ~ /[^ ]  +[^ ]/) columns = 1 }
      if (indented && l[1] ~ /^    [0-9]+\. /) {
        printf "<ol>"; item = ""
        for (i = 1; i <= n; i++) {
          s = l[i]; sub(/^ +/, "", s)
          if (s ~ /^[0-9]+\. /) { if (item != "") printf "<li>%s</li>", esc(item); sub(/^[0-9]+\. /, "", s); item = s }
          else item = item " " s
        }
        printf "<li>%s</li></ol>\n", esc(item)
      } else if (indented && !columns && l[n] ~ /\.$/) {
        s = $0; gsub(/\n */, " ", s); sub(/^ +/, "", s); printf "<p>%s</p>\n", esc(s)
      } else if (indented) {
        printf "<div class=\"card code\"><pre>"
        for (i = 1; i <= n; i++) { s = l[i]; sub(/^    /, "", s); printf "%s%s", (i > 1 ? "\n" : ""), esc(s) }
        printf "</pre></div>\n"
      } else if (n == 1 && length($0) < 40 && $0 !~ /[.:]$/) {
        printf "<h3>%s</h3>\n", esc($0)
      } else {
        s = $0; gsub(/\n/, " ", s); printf "<p>%s</p>\n", esc(s)
      }
    }'
}

section() { # id title
  printf '<section id="%s"><h2>%s</h2>\n%s\n</section>\n' "$1" "$2" "$(render)"
}

# docs writes the table of contents and the docs of one binary to files.
docs() { # binary version
  local tp=$1 v=$2 toc docs title
  toc='<a href="#overview">Overview</a>'
  docs=$("$tp" help | awk '/^The topics are/ {exit} {print}' | section overview Overview)
  for t in $("$tp" help | awk '/^The topics are/ {on = 1; next} on && /^    [a-z]/ {print $1}'); do
    title="$(tr '[:lower:]' '[:upper:]' <<<"${t:0:1}")${t:1}"
    toc+="<a href=\"#$t\">$title</a>"
    if [ "$t" = config ]; then
      docs+=$(env -i "$tp" config | sed 's/^/    /' | section config Config)
    else
      docs+=$("$tp" help "$t" | section "$t" "$title")
    fi
  done
  printf '%s' "$toc" >"$tmp/$v.toc"
  printf '%s' "$docs" >"$tmp/$v.docs"
}

versions=() kept=() last=
declare -A name
for b in "$bins"/*; do
  v=$("$b" version | awk '{print $2}')
  docs "$b" "$v"
  versions+=("$v")
done
mapfile -t versions < <(printf '%s\n' "${versions[@]}" | sort -V)
for v in "${versions[@]}"; do
  h=$(cat "$tmp/$v.toc" "$tmp/$v.docs" | sha256sum)
  [ "$h" != "$last" ] && kept+=("$v") && last=$h
  first=${kept[-1]}
  name[$first]=v$first
  [ "$v" != "$first" ] && name[$first]="v$first to v$v"
done
latest=${versions[-1]}
older=("${kept[@]:0:${#kept[@]}-1}")

menu() { # selected version
  [ ${#older[@]} -eq 0 ] && return
  local o="<option value=\"docs.html\"$([ "$1" = "$latest" ] && echo ' selected')>Latest, v$latest</option>"
  for ((i = ${#older[@]} - 1; i >= 0; i--)); do
    v=${older[i]}
    o+="<option value=\"docs-v$v.html\"$([ "$1" = "$v" ] && echo ' selected')>${name[$v]}</option>"
  done
  printf '<label class="ver">Version <select onchange="location.href=this.value">%s</select></label>' "$o"
}

fill() { # file version robots
  local label="Testpilot ${name[$2]:-v$2}"
  [ "$2" = "$latest" ] && label="Testpilot v$2"
  [ "$2" = dev ] && label="the latest Testpilot"
  TOC=$(cat "$tmp/$2.toc") DOCS=$(cat "$tmp/$2.docs") MENU=$(menu "$2") VERSION=$label ROBOTS=$3 SITE=$site \
    perl -0pi -e 's/\{\{(TOC|DOCS|MENU|VERSION|ROBOTS|SITE)\}\}/$ENV{$1}/g' "$1"
}

rm -rf "$out" && mkdir -p "$out"
cp -r index.html style.css copy.js sky.js robots.txt CNAME assets "$out/"
SITE=$site perl -0pi -e 's/\{\{SITE\}\}/$ENV{SITE}/g' "$out/index.html"
cp docs.html "$out/docs.html" && fill "$out/docs.html" "$latest" index,follow
for v in "${older[@]}"; do
  cp docs.html "$out/docs-v$v.html" && fill "$out/docs-v$v.html" "$v" noindex,follow
done

today=$(date -u +%F)
cat >"$out/sitemap.xml" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>$site/</loc><lastmod>$today</lastmod></url>
  <url><loc>$site/docs.html</loc><lastmod>$today</lastmod></url>
</urlset>
XML
printf 'Sitemap: %s/sitemap.xml\n' "$site" >>"$out/robots.txt"
echo "built $out, latest v$latest, older docs ${older[*]:-none}"
