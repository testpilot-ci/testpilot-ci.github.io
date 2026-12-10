# testpilot-site

The website for [Testpilot](https://github.com/testpilot-ci/testpilot). It is plain HTML, CSS and a little JavaScript. The docs come from `testpilot help`, and `build.sh` puts them together for every release. GitHub Pages runs it on each push and once a day.

## Languages

Each file in `lang` is one language. Whatever it leaves out stays in English, so a partial one is welcome. The docs are translated in [Testpilot itself](https://github.com/testpilot-ci/testpilot/blob/main/CONTRIBUTING.md).

To add a language, save [template.pot](https://testpilot.ci/template.pot) as `lang/CODE.po`, such as `lang/fr.po` for French. Give the language's name at the top, fill in each empty `msgstr`, keep any tags such as `<code>` as they are, and open a pull request. [Poedit](https://poedit.net) can edit these files, and update one from the template when the English changes.
