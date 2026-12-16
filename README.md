# testpilot-site

The website for [Testpilot](https://github.com/testpilot-ci/testpilot). It is plain HTML, CSS and a little JavaScript. The docs come from `testpilot help`, and `build.sh` puts them together for every release. GitHub Pages runs it on each push and once a day.

## Building it

It needs Go, to build Testpilot for the docs, and Python with the packages in `blog/requirements.txt`.

```sh
git clone https://github.com/testpilot-ci/testpilot tool
mkdir bins && (cd tool && go build -ldflags "-X main.version=dev" -o ../bins/dev .)
pip install -r blog/requirements.txt
./build.sh _site bins tool/brand
python3 -m http.server -d _site
```

The site is then at http://localhost:8000. `bins` holds one Testpilot for each version the docs should show.

## Languages

Each file in `lang` is one language, of the seven the menu names in its order, English, Português (Brasil), Español (América Latina), 日本語, 한국어, Français and Deutsch. The build stops for a language that lacks a piece of text or holds one another does not, so a language is shown only once it is whole, and all of them change together. The docs are translated in [Testpilot itself](https://github.com/testpilot-ci/testpilot/blob/main/CONTRIBUTING.md). The translations are ours, not reviewed by native speakers, and each page in another language says so.

[template.pot](https://testpilot.ci/template.pot) lists every piece of text there is. Keep any tags such as `<code>` as they are. The privacy page stays in English, which binds, with one line in each language saying so.

## Used by

[testpilot.ci/users.html](https://testpilot.ci/users.html) names the teams that use Testpilot and asked to be named. To add yours, open one pull request that does two things.

1. It adds your logo to `users`, as an SVG named in small letters, such as `my-company.svg`.
2. It adds a line to the end of `users/list.tsv` with your name, your link and the logo's file, with a tab between them.

Tick the line in the pull request that says you can speak for your company. If you are not on GitHub, send the three to product@testpilot.ci. To be taken off, ask either way, and you need not say why.

A logo is 20 kB or less, has a `viewBox` and a clear background, and holds nothing but shapes, so turn its text into paths. The build refuses one with a script, a picture, a style sheet or a link to anything outside itself, and `./users.py _site users` says why. Every logo is shown in one grey until someone points at it, so one color looks best.

The homepage shows the first eight, once there are six.

Before merging one, the owner checks three things.

1. The person can speak for the company. Their GitHub profile or commit email shows its domain, or an email from that domain says so.
2. The link is the company's own site, and the logo is theirs and looks right in grey, in light and in dark.
3. The pull request changes nothing but its own logo and its own line, the tick is there, and the build passed.

Nobody is added without asking.
