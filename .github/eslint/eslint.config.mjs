// ESLint's one configuration (spec 0016, R4), named by the scan with
// `--config .github/eslint/eslint.config.mjs` and run from the top of the
// repository, so every file pattern here is relative to it. README.md, beside
// this file, says why each plugin is here and how the pins move.
//
// The rules: every rule of every plugin, through its strictest preset (`all`
// where it has one) or, where it has none, by turning on every rule it offers,
// each set to "error", so a finding is never a warning that passes. A rule is
// turned off, or an option narrowed, only with a reason beside it of one of
// these kinds (R4): two rules ask for opposite things; two rules report the
// same thing; the rule is for a language feature, file kind or environment the
// file doesn't use; the rule's documentation marks it deprecated; or the
// maintainer decided against it, with the date.

import path from "node:path";

import comments from "@eslint-community/eslint-plugin-eslint-comments";
import css from "@eslint/css";
import js from "@eslint/js";
import json from "@eslint/json";
import markdown from "@eslint/markdown";
import htmlEslint from "@html-eslint/eslint-plugin";
import htmlParser from "@html-eslint/parser";
import stylistic from "@stylistic/eslint-plugin";
import antiTrojanSource from "eslint-plugin-anti-trojan-source";
import arrayFunc from "eslint-plugin-array-func";
import baseline from "eslint-plugin-baseline-js";
import compat from "eslint-plugin-compat";
import deMorgan from "eslint-plugin-de-morgan";
import depend from "eslint-plugin-depend";
import scriptsInHtml from "eslint-plugin-html";
import importX, { createNodeResolver } from "eslint-plugin-import-x";
import jsdoc from "eslint-plugin-jsdoc";
import n from "eslint-plugin-n";
import noUnsanitized from "eslint-plugin-no-unsanitized";
import perfectionist from "eslint-plugin-perfectionist";
import promise from "eslint-plugin-promise";
import redos from "eslint-plugin-redos";
import regexp from "eslint-plugin-regexp";
import security from "eslint-plugin-security";
import sonarjs from "eslint-plugin-sonarjs";
import unicorn from "eslint-plugin-unicorn";
import globals from "globals";
import tseslint from "typescript-eslint";

const repositoryRoot = path.resolve(import.meta.dirname, "../..");

//--------------------------------------------------------------------------
// Which files are which. The known-bad samples the scan writes in
// .github/eslint/known-bad/ (R6) are given the environment of the files they
// stand for: browser.js a browser script, node.mjs a Node module, page.html a
// page, and the .css, .json and .md samples their kinds.

const knownBad = ".github/eslint/known-bad";
const jsFiles = ["**/*.js", "**/*.mjs", "**/*.cjs"];
const pageFiles = ["**/*.html", "**/*.htm"];
// The site's browser scripts: classic scripts, sharing globals across files.
const browserScripts = ["src/js/**/*.js", "src/admin/*.js", `${knownBad}/browser.js`];
// Node ES modules, each group with the Node version it runs on (R4).
const lambdas = ["lambda/**/*.mjs", "lambda/**/*.js"];
const trainingScripts = ["src/admin/training/**/*.mjs"];
const accessibilityCheck = [".github/a11y/**/*.mjs"];
const ownScripts = [".github/eslint/*.mjs", `${knownBad}/*.mjs`];
const nodeModules = [...lambdas, ...trainingScripts, ...accessibilityCheck, ...ownScripts];
// CommonJS, of which there is none today; R2 picks .cjs, so it is covered.
const commonJs = ["**/*.cjs"];

// The Node versions eslint-plugin-n checks each group against (R4): the
// Lambdas' runtime as their CloudFormation templates name it (nodejs22.x);
// for the training scripts and this file, R3's pinned Node (node.env); for
// the accessibility check, the Node of the Playwright image accessibility.yml
// pins (its Dockerfile.noble at v1.64.1 sets NODE_VERSION=24).
const nodeVersions = {
    accessibilityCheck: ">=24.0.0",
    lambdas: ">=22.0.0",
    pinned: ">=26.14.0",
};

// The AWS SDK packages the Lambda runtime provides, which aren't installed
// beside the Lambdas (F4): named as provided, so the rules that look for a
// missing import still report any other.
const providedByLambdaRuntime = [
    "@aws-sdk/client-cognito-identity-provider",
    "@aws-sdk/client-dynamodb",
    "@aws-sdk/client-pinpoint-sms-voice-v2",
    "@aws-sdk/client-s3",
    "@aws-sdk/client-secrets-manager",
    "@aws-sdk/client-sesv2",
    "@aws-sdk/client-sqs",
    "@aws-sdk/client-ssm",
    "@aws-sdk/lib-dynamodb",
    "@aws-sdk/s3-request-presigner",
];

// The globals the browser scripts share, each listed once with the file that
// defines it (F3). `no-undef` reads this list in every browser script and page
// that uses them; `no-unused-vars` is narrowed by the same list in the file
// that defines them (below), a narrowing whose reason is the list itself.
// Empty today: the scripts share values only as properties of `window`
// (`window.AAFA_CMS`, set in src/js/config.js and read as `window.AAFA_CMS`),
// which `no-undef` doesn't look at; a run with the list empty drew no
// `no-undef` finding in any browser script or page (2026-12-12). A bare name
// one script defines for another goes here, as
// `"src/js/<file>.js": ["<name>"]`, never in a `/* global */` comment, which
// R6 refuses.
const sharedGlobals = {};
const sharedGlobalNames = Object.fromEntries(
    Object.values(sharedGlobals).flat().map((name) => [name, "readonly"]),
);

// The browsers the site supports, named once (R4): Baseline "widely
// available", given here to eslint-plugin-baseline-js and, as the matching
// browserslist query ("baseline widely available"), to eslint-plugin-compat
// in package.json.
const baselineTarget = "widely";

//--------------------------------------------------------------------------
// Helpers.

// Every rule a plugin offers, at "error". A rule its documentation marks
// deprecated is left out (R4: deprecated).
function everyRule(prefix, plugin) {
    return Object.fromEntries(
        Object.entries(plugin.rules)
            .filter(([, rule]) => !rule.meta?.deprecated)
            .map(([name]) => [`${prefix}/${name}`, "error"]),
    );
}

// The same configuration objects, for the files given, after spreading them
// (F10): every rule a preset set to "warn" set to "error" instead, its
// options kept (F10), and every rule a preset turns off left out, so that each
// rule turned off here is turned off below, with its reason beside it (R4).
function forFiles(files, ...configs) {
    return configs.flat().map((config) => ({
        ...config,
        files,
        ...(config.rules && {
            rules: Object.fromEntries(
                Object.entries(config.rules)
                    .filter(([, setting]) => !isOff(setting))
                    .map(([name, setting]) => [name, asError(setting)]),
            ),
        }),
    }));
}

function isOff(setting) {
    const level = Array.isArray(setting) ? setting[0] : setting;
    return level === "off" || level === 0;
}

function asError(setting) {
    const isWarn = (level) => level === "warn" || level === 1;
    if (Array.isArray(setting)) {
        return isWarn(setting[0]) ? ["error", ...setting.slice(1)] : setting;
    }
    return isWarn(setting) ? "error" : setting;
}

// The rules of a preset that isn't in flat form (F10), taken out of it
// rather than spread.
function rulesOf(preset) {
    return Object.fromEntries(
        Object.entries(preset.rules)
            .filter(([, setting]) => !isOff(setting))
            .map(([name, setting]) => [name, asError(setting)]),
    );
}

//--------------------------------------------------------------------------
// The JavaScript rules, for the .js, .mjs and .cjs files and the pages'
// inline scripts.

const javaScriptRules = [
    js.configs.all,
    { plugins: { security }, rules: everyRule("security", security) },
    { plugins: { "no-unsanitized": noUnsanitized }, rules: everyRule("no-unsanitized", noUnsanitized) },
    { plugins: { sonarjs }, rules: everyRule("sonarjs", sonarjs) },
    unicorn.configs.all,
    regexp.configs["flat/all"],
    { plugins: { redos }, rules: everyRule("redos", redos) },
    { plugins: { promise }, rules: everyRule("promise", promise) },
    { plugins: { "@eslint-community/eslint-comments": comments }, rules: everyRule("@eslint-community/eslint-comments", comments) },
    // eslint-plugin-jsdoc's all-error preset. It leaves out (turns off) 12
    // of its rules, which are therefore not on here: check-examples, which
    // its documentation marks deprecated (R4: deprecated); no-types,
    // no-unnecessary-type-assertion and the four ts-* rules, which are for
    // TypeScript projects and TypeScript's own syntax (R4: a language feature
    // the files don't use; no-types also asks the opposite of
    // require-param-type, which is kept); and match-name, no-missing-syntax,
    // no-restricted-syntax, require-tags and text-escaping, which report
    // nothing until told what to look for.
    jsdoc.configs["flat/all-error"],
    stylistic.configs.all,
    { plugins: { "de-morgan": deMorgan }, rules: everyRule("de-morgan", deMorgan) },
    arrayFunc.configs.all,
    // eslint-plugin-perfectionist has no `all`; its strictest presets are
    // its three recommended ones, which differ only in the sort order, and the
    // natural one is used. They leave out sort-arrays and
    // sort-constructor-parameters, which apply only where they are told which
    // arrays or calls to sort (their required `useConfigurationIf`).
    perfectionist.configs["recommended-natural"],
    { plugins: { depend }, rules: everyRule("depend", depend) },
    { plugins: { "anti-trojan-source": antiTrojanSource }, rules: everyRule("anti-trojan-source", antiTrojanSource) },
];

// Opposites and duplicates among the rules above, each turned off with the
// rule kept named (R4).
const javaScriptChoices = {
    // Two rules report the same thing, each core rule below and the rule of
    // eslint-plugin-unicorn or eslint-plugin-regexp named beside it, which is
    // kept (the plugins' `all` presets turn these core rules off for the same
    // reason).
    "id-match": "off", // unicorn/id-match
    "logical-assignment-operators": "off", // unicorn/logical-assignment-operators
    "no-empty-character-class": "off", // regexp/no-empty-character-class
    "no-invalid-regexp": "off", // regexp/no-invalid-regexp
    "no-negated-condition": "off", // unicorn/no-negated-condition
    "no-nested-ternary": "off", // unicorn/no-nested-ternary
    "no-process-exit": "off", // unicorn/no-process-exit
    "no-useless-backreference": "off", // regexp/no-useless-backreference
    // Two rules report the same thing: perfectionist/sort-objects is kept.
    "sort-keys": "off",
    // Two rules report the same thing: perfectionist/sort-imports is kept.
    "sort-imports": "off",
    // Two rules ask for opposite things: unicorn/prefer-ternary asks for a
    // ternary where no-ternary forbids one; unicorn/prefer-ternary is kept,
    // pending the maintainer's decision on style-only rules (T201).
    "no-ternary": "off",
};

//--------------------------------------------------------------------------

export default [
    // R6: every directive comment (eslint-disable, global and the rest) is
    // ignored and reported as a message with no rule, which the scan fails as
    // "couldn't look". The scan doesn't pass --no-inline-config, which would
    // ignore them without a word.
    {
        linterOptions: {
            noInlineConfig: true,
            reportUnusedDisableDirectives: "error",
            reportUnusedInlineConfigs: "error",
        },
    },

    // JavaScript files and the pages' inline scripts.
    ...forFiles([...jsFiles, ...pageFiles], javaScriptRules),
    { files: [...jsFiles, ...pageFiles], rules: javaScriptChoices },

    // Imports, for the files that have them (eslint-plugin-import-x, every
    // rule). Not for the pages' inline scripts, which are classic scripts with
    // no imports (R4: a file kind the file doesn't use).
    ...forFiles(jsFiles, { plugins: { "import-x": importX }, rules: everyRule("import-x", importX) }),
    {
        files: jsFiles,
        rules: {
            // Two rules ask for opposite things: import-x/no-default-export is
            // kept, and its opposite import-x/prefer-default-export is off.
            "import-x/prefer-default-export": "off",
            // Two rules ask for opposite things: import-x/no-named-export forbids
            // what import-x/no-default-export requires; no-default-export is kept.
            "import-x/no-named-export": "off",
        },
        settings: {
            "import-x/resolver-next": [createNodeResolver()],
        },
    },
    {
        // eslint.config.mjs must export a default (ESLint's flat configuration
        // format): import-x/no-default-export doesn't apply to it (R4: an
        // environment the file doesn't use, a module loaded by ESLint).
        files: [".github/eslint/eslint.config.mjs"],
        rules: { "import-x/no-default-export": "off" },
    },

    // typescript-eslint's strict type-checked set, on the .js, .mjs and .cjs
    // files only: its parser can't read the pages' inline scripts (R4).
    ...forFiles(jsFiles, tseslint.configs.strictTypeChecked.filter((config) => config.name !== "typescript-eslint/eslint-recommended")),
    {
        files: jsFiles,
        languageOptions: {
            parserOptions: {
                project: path.join(import.meta.dirname, "tsconfig.json"),
                tsconfigRootDir: repositoryRoot,
            },
        },
        rules: {
            // Two rules report the same thing, each core rule below and the
            // typescript-eslint rule named beside it, which reads types and is
            // kept (its strict-type-checked preset turns the core rules off for
            // the same reason). The core rules stay on for the pages' inline
            // scripts, where typescript-eslint doesn't run.
            "no-array-constructor": "off", // @typescript-eslint/no-array-constructor
            "no-implied-eval": "off", // @typescript-eslint/no-implied-eval
            "no-return-await": "off", // @typescript-eslint/return-await
            "no-throw-literal": "off", // @typescript-eslint/only-throw-error
            "no-unused-expressions": "off", // @typescript-eslint/no-unused-expressions
            "no-unused-vars": "off", // @typescript-eslint/no-unused-vars
            "no-useless-constructor": "off", // @typescript-eslint/no-useless-constructor
            "prefer-promise-reject-errors": "off", // @typescript-eslint/prefer-promise-reject-errors
            "require-await": "off", // @typescript-eslint/require-await
            // The maintainer's decision (2026-12-12T01:43Z, spec 0016's
            // Decisions): typescript-eslint's no-unsafe-* and restrict-* rules
            // can't be met without JSDoc types, since values from JSON.parse
            // and fetch are `any`. Only these @typescript-eslint/ rules.
            ...Object.fromEntries(
                Object.keys(tseslint.plugin.rules)
                    .filter((name) => name.startsWith("no-unsafe-") || name.startsWith("restrict-"))
                    .map((name) => [`@typescript-eslint/${name}`, "off"]),
            ),
        },
    },

    // The browser scripts and the pages: browser globals, classic scripts,
    // the shared globals, and the browser-support plugins.
    {
        files: [...browserScripts, ...pageFiles],
        languageOptions: {
            ecmaVersion: "latest",
            globals: { ...globals.browser, ...sharedGlobalNames },
            sourceType: "script",
        },
    },
    ...forFiles([...browserScripts, ...pageFiles], {
        plugins: { compat },
        rules: everyRule("compat", compat),
    }),
    ...forFiles([...browserScripts, ...pageFiles], {
        plugins: { "baseline-js": baseline },
        rules: {
            ...everyRule("baseline-js", baseline),
            ...baseline.configs.recommended({ available: baselineTarget }).rules,
        },
    }),
    // no-unused-vars in the file that defines each shared global, narrowed by
    // the list itself (F3): the file defines it for the others. In the .js
    // files typescript-eslint's no-unused-vars is the one on (above).
    ...Object.entries(sharedGlobals).map(([file, names]) => ({
        files: [file],
        rules: {
            "@typescript-eslint/no-unused-vars": ["error", { varsIgnorePattern: `^(?:${names.join("|")})$` }],
        },
    })),

    // Node ES modules, with eslint-plugin-n's every rule (its `all` preset)
    // and each group's Node version.
    ...forFiles([...nodeModules, ...commonJs], n.configs["flat/all"]),
    {
        files: nodeModules,
        languageOptions: { ecmaVersion: "latest", globals: globals.node, sourceType: "module" },
    },
    {
        files: commonJs,
        languageOptions: { ecmaVersion: "latest", globals: globals.node, sourceType: "commonjs" },
    },
    {
        files: lambdas,
        settings: {
            "import-x/core-modules": providedByLambdaRuntime,
            "node": { allowModules: providedByLambdaRuntime, version: nodeVersions.lambdas },
        },
    },
    {
        // import-x/no-nodejs-modules forbids Node's built-in modules, for code
        // that must run in a browser; these files run on Node (R4: an
        // environment the files don't use). It stays on for every other file.
        files: [...nodeModules, ...commonJs],
        rules: { "import-x/no-nodejs-modules": "off" },
    },
    { files: [...trainingScripts, ...ownScripts], settings: { node: { version: nodeVersions.pinned } } },
    { files: accessibilityCheck, settings: { node: { version: nodeVersions.accessibilityCheck } } },
    {
        // The accessibility check's functions handed to Playwright's
        // page.evaluate run in the browser (F3), so it has browser globals too.
        files: accessibilityCheck,
        languageOptions: { globals: { ...globals.node, ...globals.browser } },
    },

    // The pages: the HTML through @html-eslint's `all`, and their inline
    // scripts as JavaScript through eslint-plugin-html, in this one object with
    // @html-eslint's parser and no `language` option, so each page is linted
    // once (F11).
    {
        files: pageFiles,
        languageOptions: { parser: htmlParser },
        plugins: { "@html-eslint": htmlEslint, html: scriptsInHtml },
        rules: rulesOf(htmlEslint.configs["flat/all"]),
    },
    ...forFiles(pageFiles, unicorn.configs["recommended-html"]),
    {
        // eslint-plugin-html runs every rule of this object over the page's
        // HTML as @html-eslint's parser reads it, and then over its inline
        // scripts. The rules below read comments or indentation, take the
        // HTML's for JavaScript's there, and stop ESLint with a TypeError
        // (ESLint 10.16.0, eslint-plugin-html 8.2.1, @html-eslint 0.69.0,
        // 2026-12-12: capitalized-comments and @stylistic/spaced-comment on
        // every page; @stylistic/indent and 45 of eslint-plugin-jsdoc's rules
        // on docs/field-guide.html). So they are off for the pages: R4, a file
        // kind the rule doesn't read (HTML), which takes them off the pages'
        // short inline scripts too; @html-eslint/indent checks the pages'
        // indentation. They stay on for every .js, .mjs and .cjs file.
        files: pageFiles,
        rules: {
            ...Object.fromEntries(Object.keys(jsdoc.rules).map((name) => [`jsdoc/${name}`, "off"])),
            "@stylistic/indent": "off",
            "@stylistic/spaced-comment": "off",
            "capitalized-comments": "off",
        },
    },
    {
        // @stylistic/lines-around-comment stops ESLint with a TypeError on a
        // file whose first line is a hashbang (`#!/usr/bin/env node`) followed
        // by a comment, as these three Node scripts are (ESLint 10.16.0 run
        // from its command line, @stylistic 6.0.1, 2026-12-12). A rule that
        // can't read a file isn't one of R4's kinds of reason; it is off for
        // these files alone until the maintainer decides (spec 0016's build,
        // a question put to the maintainer), so the scan can read them.
        files: [".github/a11y/check.mjs", "src/admin/training/check.mjs", "src/admin/training/generate-audio.mjs"],
        rules: { "@stylistic/lines-around-comment": "off" },
    },

    // CSS, JSON and Markdown: every rule of ESLint's own language plugin for
    // each, and eslint-plugin-unicorn's preset for the kind.
    {
        files: ["**/*.css"],
        language: "css/css",
        plugins: { css },
        rules: everyRule("css", css),
    },
    ...forFiles(["**/*.css"], unicorn.configs["recommended-css"]),
    {
        files: ["**/*.json"],
        language: "json/json",
        plugins: { json },
        rules: everyRule("json", json),
    },
    ...forFiles(["**/*.json"], unicorn.configs["recommended-json"]),
    {
        files: ["**/*.md"],
        language: "markdown/gfm",
        plugins: { markdown },
        rules: everyRule("markdown", markdown),
    },
    ...forFiles(["**/*.md"], unicorn.configs["recommended-markdown"]),
];
