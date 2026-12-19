#!/usr/bin/env bash
# Builds the site into OUT. BINS is a folder holding one testpilot binary per
# release. The newest release becomes docs.html, and every older release
# whose help text differs from the one after it gets a page of its own.
# Releases with the same help text share a page and a line in the version
# menu, such as v0.1.0 to v0.1.1.
#
#   ./build.sh _site bins brand
#
# BRAND is the folder of logos from Testpilot itself.
set -euo pipefail
out=$1 bins=$2 brand=$3
site=${SITE_URL:-https://testpilot.ci}
# What is live. A page keeps what is between <!--when NAME--> and <!--/when-->
# only once NAME is listed here, and what is between <!--unless NAME--> and
# <!--/unless--> only until then.
live=${LIVE-}
tmp=$(mktemp -d) && trap 'rm -rf "$tmp"' EXIT

# render turns help text into HTML. Indented blocks become code, or tables
# if they have columns. Numbered blocks become lists, short lines on their
# own become headings, and the rest becomes paragraphs.
render() { # id
  awk -v RS= -v id="$1" '
    function slug(s) { s = tolower(s); gsub(/[^a-z0-9]+/, "-", s); return s }
    # mark sets names of files, settings and commands apart from the words
    # around them, and links each help topic.
    function mark(s,   out, w, t) {
      s = esc(s)
      while (match(s, /testpilot (setup github|[a-z]+( --[a-z]+)?)|[A-Za-z0-9_\/.-]+\.(env|sh|ps1|qcow2|vhdx|jsonl|nft|pem|md)(\.example)?|--[a-z]+-[a-z]+|[A-Z]+(_[A-Z]+)+(=[a-z-]+)?|SERVICE_?|BACKEND|RESUME|RUN|INSTANT|DISK|SIZE|IMAGE|KEEP|ARCH|LABELS|CPUS|MEMORY|SHARE|POOL|NAME=value|NOMBRE=valor|runs-on|owner\/repo|my-org|images\/guest|-PublicKey/)) {
        w = substr(s, RSTART, RLENGTH); t = substr(s, RSTART + RLENGTH)
        out = out substr(s, 1, RSTART - 1)
        # A word such as linux.shell only starts like a file name.
        if (w ~ /\.[a-z0-9]+$/ && t ~ /^[A-Za-z0-9]/) out = out w
        else if (w == "testpilot help" && match(t, /^ [a-z]+/)) {
          w = w substr(t, 1, RLENGTH)
          out = out "<a href=\"#" substr(t, 2, RLENGTH - 1) "\"><code translate=\"no\">" w "</code></a>"
          t = substr(t, RLENGTH + 1)
        } else out = out "<code translate=\"no\">" w "</code>"
        s = t
      }
      return out s
    }
    function esc(s) { gsub(/&/, "\\&amp;", s); gsub(/</, "\\&lt;", s); gsub(/>/, "\\&gt;", s); return s }
    {
      n = split($0, l, "\n"); indented = 1; columns = (l[1] ~ /[^ ]  +[^ ]/)
      for (i = 1; i <= n; i++) { if (l[i] !~ /^    /) indented = 0; if (l[i] !~ /^     |[^ ]  +[^ ]/) columns = 0 }
      if (indented && l[1] ~ /^    [0-9]+\. /) {
        printf "<ol>"; item = ""
        for (i = 1; i <= n; i++) {
          s = l[i]; sub(/^ +/, "", s)
          if (s ~ /^[0-9]+\. /) { if (item != "") printf "<li>%s</li>", mark(item); sub(/^[0-9]+\. /, "", s); item = s }
          else item = item " " s
        }
        printf "<li>%s</li></ol>\n", mark(item)
      } else if (indented && columns) {
        row = ""
        for (i = 1; i <= n; i++) {
          s = l[i]; sub(/^    /, "", s)
          if (s ~ /^ /) { sub(/^ +/, "", s); row = row " " mark(s); continue }
          if (row != "") rows = rows row "</td></tr>"
          m = split(s, c, /  +/); row = "<tr><td translate=\"no\"><code>" esc(c[1]) "</code>"
          for (j = 2; j <= m; j++) row = row "</td><td>" mark(c[j])
        }
        printf "<div class=\"scroll\"><table>%s</td></tr></table></div>\n", rows row; rows = ""
      } else if (indented) {
        printf "<div class=\"card code\"><pre>"
        for (i = 1; i <= n; i++) { s = l[i]; sub(/^    /, "", s); printf "%s%s", (i > 1 ? "\n" : ""), esc(s) }
        printf "</pre></div>\n"
      } else if (n == 1 && length($0) < 40 && $0 !~ /([.:]|。|：)$/) {
        printf "<h3 id=\"%s-%s\">%s</h3>\n", id, slug($0), esc($0)
      } else {
        s = $0; gsub(/\n/, " ", s); printf "<p>%s</p>\n", mark(s)
      }
    }'
}

# fold closes the parts that few readers need on a first visit, from their
# heading to the next one. A link to a heading inside still opens it.
fold() {
  perl -ne '
    BEGIN { %f = map { $_ => 1 } qw(setup-checking-a-download setup-upgrading setup-removing-testpilot
      backends-your-own-backend services-your-own-service services-your-own-script services-busy-services
      services-large-fleets-on-github services-how-bitbucket-steps-are-handed-out services-bitbucket-limits
      services-when-bitbucket-machines-are-lost) }
    if (/^<!--nofold-->$/) { $off = 1; next }
    if (!$off && /^<h3 id="([^"]+)"/) {
      print "</div></details>\n" if $open; $open = $f{$1};
      if ($open) { chomp; print "<details class=\"fold\"><summary>$_</summary><div>\n"; next }
    }
    print;
    END { print "</div></details>\n" if $open }'
}

# heads lists the ids of a topic's headings in English, in their order.
heads() { # id
  render "$1" | grep -o '^<h3 id="[^"]*"' | cut -d'"' -f2
}

# same gives each heading the id of the English heading in its place, so
# that links and folds work whatever a language calls it. If the language
# has another number of headings, its own ids stay, and nothing is folded.
same() { # english ids
  IDS=$1 perl -0pe '
    my @ids = split /\n/, $ENV{IDS};
    my $n = () = /^<h3 id="/mg;
    if ($n == @ids) { my $i = 0; s/^<h3 id="[^"]*"/"<h3 id=\"" . $ids[$i++] . "\""/mge } else { $_ = "<!--nofold-->\n$_" }'
}

section() { # id title [english ids]
  printf '<section id="%s"><h2>%s</h2>\n<!--help-->%s<!--/help-->\n</section>\n' "$1" "$2" "$(render "$1" | same "${3-}" | fold)"
}

# docs writes the table of contents and the docs of one binary to files.
docs() { # binary language name
  local tp=$1 lang=$2 v=$3 toc docs title
  # The topics are grouped in the menu, and any new one goes under More.
  local -A group=([setup]=Start [backends]='Run jobs' [images]='Run jobs' [services]='Run jobs' [labels]='Run jobs'
    [logs]='Look after it' [security]='Look after it')
  local last=Start g
  toc='<span class="grp">Start</span><a href="#overview">Overview</a>'
  # The overview ends with a line about the topics, and then their list.
  local intro='/(^|\n)    setup / {exit} NR > 1 {print last} {last = $0}'
  docs=$(LC_ALL=$lang "$tp" help | awk -v RS= -v ORS='\n\n' "$intro" | section overview Overview \
    "$(LC_ALL=C "$tp" help | awk -v RS= -v ORS='\n\n' "$intro" | heads overview)")
  for t in $(LC_ALL=$lang "$tp" help | awk '/^    setup / {on = 1} on && /^    [a-z]/ {print $1}'); do
    title="$(tr '[:lower:]' '[:upper:]' <<<"${t:0:1}")${t:1}"
    g=${group[$t]:-More}
    [ "$g" != "$last" ] && toc+="<span class=\"grp\">$g</span>" && last=$g
    toc+="<a href=\"#$t\">$title</a>"
    if [ "$t" = config ]; then
      docs+=$(env -i "$tp" config | sed 's/^/    /' | section config Config)
    else
      docs+=$(LC_ALL=$lang "$tp" help "$t" | section "$t" "$title" "$(LC_ALL=C "$tp" help "$t" | heads "$t")")
    fi
  done
  printf '%s' "$toc" >"$tmp/$v.toc"
  printf '%s' "$docs" >"$tmp/$v.docs"
}

versions=() kept=() last=
declare -A name binary
for b in "$bins"/*; do
  v=$("$b" version | awk '{print $2}')
  docs "$b" en "$v"
  binary[$v]=$b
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
# Each release is live too, as v090 for 0.9.0, so a page can wait for one.
live+=$(printf ' v%s' "${versions[@]//./}")
older=("${kept[@]:0:${#kept[@]}-1}")

pick() { # page text selected version note
  printf '<a href="%s"%s><span translate="no">%s</span>%s</a>' "$1" "$([ "$3" = "$4" ] && echo ' aria-current="true"')" "$2" "${5-}"
}

menu() { # selected version
  [ ${#older[@]} -eq 0 ] && return
  local o i v
  o=$(pick docs.html "v$latest" "$1" "$latest" ' <b>Latest</b>')
  for ((i = ${#older[@]} - 1; i >= 0; i--)); do
    v=${older[i]}
    o+=$(pick "docs-v$v.html" "${name[$v]}" "$1" "$v")
  done
  printf '<details class="pick ver"><summary><span translate="no">%s</span><svg viewBox="0 0 10 6" width="10" height="6" aria-hidden="true"><path d="M1 1l4 4 4-4"/></svg></summary><div><nav>%s</nav></div></details>' "${name[$1]:-v$1}" "$o"
}

# The docs go by file, as the help of 1.1.0 is longer than one variable of
# the environment may be.
fill() { # file version robots name
  TOC=$tmp/$4.toc DOCS=$tmp/$4.docs MENU=$(menu "$2") ROBOTS=$3 SITE=$site \
    perl -0pi -e 'BEGIN { for (qw(TOC DOCS)) { open my $f, "<", $ENV{$_} or die; local $/; ($ENV{$_} = <$f>) =~ s/\n\z// } }
      s/\{\{(TOC|DOCS|MENU|ROBOTS|SITE)\}\}/$ENV{$1}/g' "$1"
}

rm -rf "$out" && mkdir -p "$out"
cp -r index.html brand.html download.html privacy.html users.html style.css *.js robots.txt favicon.ico icon* apple-touch-icon.png manifest.webmanifest CNAME key.gpg assets "$out/"
SITE=$site perl -pi -e 's/\{\{SITE\}\}/$ENV{SITE}/g' "$out/index.html" "$out/brand.html" "$out/download.html" "$out/privacy.html" "$out/users.html"
cp -r "$brand" "$out/assets/brand"
(cd "$out/assets/brand" && python3 -m zipfile -c testpilot-brand.zip *)
for f in $(grep -oP '(?<=")assets/brand/[^"]+' brand.html); do
  [ -f "$out/$f" ] || { echo "brand.html links to $f, which is missing"; exit 1; }
done
cp docs.html "$out/docs.html" && fill "$out/docs.html" "$latest" index,follow "$latest"
for v in "${older[@]}"; do
  cp docs.html "$out/docs-v$v.html" && fill "$out/docs-v$v.html" "$v" noindex,follow "$v"
done

# The download page names the newest release, and the size of each of its
# files as GitHub gives them. Without an answer from GitHub it leaves the
# sizes out, unless NEED_RELEASE is set, as the publish workflow sets it, so
# that no page goes out without them and the sentence below.
sizes=$(./release.sh "v$latest") || sizes=
[ -n "$sizes" ] || [ -z "${NEED_RELEASE-}" ] || { echo "so the site is not built"; exit 1; }
# A release whose Windows programs have no Authenticode signature lists
# windows-unsigned.txt, and the download page says so while it is the newest.
grep -q '^windows-unsigned.txt ' <<<"$sizes" && live+=" unsigned"
VERSION=$latest SIZES=$sizes perl -pi -e 'my %size = $ENV{SIZES} =~ /^(\S+) (.+)$/mg;
  s/\{\{VERSION\}\}/$ENV{VERSION}/g; s/\{\{SIZE (\S+)\}\}/$size{$1} \/\/ ""/ge' "$out/download.html"

# Every lang/CODE.po adds the site in another language. The docs in that
# language come from the newest release.
for po in lang/*.po; do
  [ -f "$po" ] || continue
  code=$(basename "$po" .po)
  docs "${binary[$latest]}" "$code" "$code"
  mkdir "$out/$code"
  cp docs.html "$out/$code/docs.html" && fill "$out/$code/docs.html" "$latest" index,follow "$code"
done

# One page answers for every address that leads nowhere.
cp 404.html "$out/"

# The styles and scripts get a new address when they change, so that nobody
# sees a page with old ones. The menu and the footer are the same on every page.
NAV=$(cat nav.html) FOOTER=$(cat footer.html) HASH=$(cat style.css ./*.js | sha256sum | cut -c1-8) find "$out" -name '*.html' -exec \
  perl -pi -e 's/\{\{(NAV|FOOTER)\}\}/$ENV{$1}\n/; s/((?:href|src)="(?:style\.css|\w+\.js))"/$1?v=$ENV{HASH}"/g' {} +

# The innermost parts are settled first, as one can be inside another.
LIVE=" $live " find "$out" -name '*.html' -exec perl -0pi -e '
  1 while s{<!--(when|unless) (\w+)-->((?:(?!<!--(?:when|unless) ).)*?)<!--/\1-->\n?}{
    my ($kind, $name, $part) = ($1, $2, $3);
    (index($ENV{LIVE}, " $name ") < 0 xor $kind eq "when") ? $part : ""}se' {} +

find "$out" -name 'docs*.html' -exec sed -i '0,/<a href="docs.html"/s//& aria-current="page"/' {} +

./users.py "$out" "${USERS:-users}"
blog/build.py "$out" "$site"
./translate.py "$out" "$site"

cat >"$out/sitemap.xml" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
$(cd "$out" && for f in $(printf '%s\n' {,*/}{index,docs,download,brand,privacy,users}.html blog/*.html | sort -u); do
    [ ! -f "$f" ] || echo "  <url><loc>$site/${f%index.html}</loc></url>"
  done)
</urlset>
XML
printf 'Sitemap: %s/sitemap.xml\n' "$site" >>"$out/robots.txt"
echo "built $out, latest v$latest, older docs ${older[*]:-none}"
