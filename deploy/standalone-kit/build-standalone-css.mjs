import fs from "fs";
import path from "path";
import postcss from "postcss";
import tailwindcss from "@tailwindcss/postcss";

const source = path.resolve("src/app.css");
const css = fs.readFileSync(source, "utf8");
const result = await postcss([tailwindcss()]).process(css, { from: source });
const darkOverrides = fs.readFileSync(
    path.resolve("src/routes/standalone-dark.css"),
    "utf8"
);
const output = path.resolve("build/standalone.css");
const standaloneCss = `${result.css}\n${darkOverrides}`;
fs.writeFileSync(output, standaloneCss, "utf8");

const docsBase = `/docs/${process.env.DOCS_LIBRARY || "deep-rl-course"}/${
    process.env.DOCS_VERSION || "main"
}/${process.env.DOCS_LANGUAGE || "zh"}`;
const stylesheet = `<link rel="stylesheet" href="${docsBase}/standalone.css">`;

function injectStylesheet(directory) {
    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
        const file = path.join(directory, entry.name);
        if (entry.isDirectory()) {
            injectStylesheet(file);
        } else if (entry.name.endsWith(".html")) {
            const html = fs.readFileSync(file, "utf8");
            if (!html.includes("/standalone.css")) {
                const updated = html.includes("</head>")
                    ? html.replace("</head>", `${stylesheet}</head>`)
                    : html.replace("\n", `\n\t\t${stylesheet}\n`);
                fs.writeFileSync(file, updated, "utf8");
            }
        }
    }
}

injectStylesheet(path.resolve("build"));
console.log(`Standalone stylesheet: ${output} (${standaloneCss.length} bytes)`);
