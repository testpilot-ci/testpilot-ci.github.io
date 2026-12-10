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

# render turns help text into HTML. Indented blocks become code, or tables
# if they have columns. Numbered blocks become lists, short lines on their
# own become headings, and the rest becomes paragraphs.
render() {
  awk -v RS= '
    function esc(s) { gsub(/&/, "\\&amp;", s); gsub(/</, "\\&lt;", s); gsub(/>/, "\\&gt;", s); return s }
    {
      n = split($0, l, "\n"); indented = 1; columns = (l[1] ~ /[^ ]  +[^ ]/)
      for (i = 1; i <= n; i++) { if (l[i] !~ /^    /) indented = 0; if (l[i] !~ /^     |[^ ]  +[^ ]/) columns = 0 }
      if (indented && l[1] ~ /^    [0-9]+\. /) {
        printf "<ol>"; item = ""
        for (i = 1; i <= n; i++) {
          s = l[i]; sub(/^ +/, "", s)
          if (s ~ /^[0-9]+\. /) { if (item != "") printf "<li>%s</li>", esc(item); sub(/^[0-9]+\. /, "", s); item = s }
          else item = item " " s
        }
        printf "<li>%s</li></ol>\n", esc(item)
      } else if (indented && columns) {
        row = ""
        for (i = 1; i <= n; i++) {
          s = l[i]; sub(/^    /, "", s)
          if (s ~ /^ /) { sub(/^ +/, "", s); row = row " " esc(s); continue }
          if (row != "") rows = rows row "</td></tr>"
          m = split(s, c, /  +/); row = "<tr><td translate=\"no\"><code>" esc(c[1]) "</code>"
          for (j = 2; j <= m; j++) row = row "</td><td>" esc(c[j])
        }
        printf "<div class=\"scroll\"><table>%s</td></tr></table></div>\n", rows row; rows = ""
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
  local o="<option value=\"docs.html\"$([ "$1" = "$latest" ] && echo ' selected')>v$latest</option>"
  for ((i = ${#older[@]} - 1; i >= 0; i--)); do
    v=${older[i]}
    o+="<option value=\"docs-v$v.html\"$([ "$1" = "$v" ] && echo ' selected')>${name[$v]}</option>"
  done
  printf '<label class="ver"><span>Version</span> <select onchange="location.href=this.value">%s</select></label>' "$o"
}

fill() { # file version robots
  TOC=$(cat "$tmp/$2.toc") DOCS=$(cat "$tmp/$2.docs") MENU=$(menu "$2") ROBOTS=$3 SITE=$site \
    perl -0pi -e 's/\{\{(TOC|DOCS|MENU|ROBOTS|SITE)\}\}/$ENV{$1}/g' "$1"
}

rm -rf "$out" && mkdir -p "$out"
cp -r index.html privacy.html style.css *.js robots.txt CNAME assets "$out/"
SITE=$site perl -pi -e 's/\{\{SITE\}\}/$ENV{SITE}/g' "$out/index.html" "$out/privacy.html"
cp docs.html "$out/docs.html" && fill "$out/docs.html" "$latest" index,follow
for v in "${older[@]}"; do
  cp docs.html "$out/docs-v$v.html" && fill "$out/docs-v$v.html" "$v" noindex,follow
done

CONSENT=$(cat consent.html) perl -pi -e 's/\{\{CONSENT\}\}/$ENV{CONSENT}/' "$out"/*.html

# Every lang/CODE.po adds the site in another language.
./translate.py "$out" "$site"

today=$(date -u +%F)
cat >"$out/sitemap.xml" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
$(cd "$out" && for f in {,*/}{index,docs,privacy}.html; do
    [ ! -f "$f" ] || echo "  <url><loc>$site/${f%index.html}</loc><lastmod>$today</lastmod></url>"
  done)
</urlset>
XML
printf 'Sitemap: %s/sitemap.xml\n' "$site" >>"$out/robots.txt"
echo "built $out, latest v$latest, older docs ${older[*]:-none}"
