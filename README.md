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

Each file in `lang` is one language. Whatever it leaves out stays in English, so a partial one is welcome. The docs are translated in [Testpilot itself](https://github.com/testpilot-ci/testpilot/blob/main/CONTRIBUTING.md).

To add a language, save [template.pot](https://testpilot.ci/template.pot) as `lang/CODE.po`, such as `lang/fr.po` for French. Give the language's name at the top, fill in each empty `msgstr`, keep any tags such as `<code>` as they are, and open a pull request. [Poedit](https://poedit.net) can edit these files, and update one from the template when the English changes.
