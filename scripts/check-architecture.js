const fs = require("fs");
const path = require("path");

const sourceRoot = path.resolve(__dirname, "../src");
const sourceExtensions = [".js", ".jsx", ".ts", ".tsx"];
const featureLayers = new Set([
  "application",
  "assets",
  "config",
  "content",
  "domain",
  "infrastructure",
  "presentation",
  "public",
]);
const presentationPackages = [
  /^react$/,
  /^react-bootstrap$/,
  /^react-helmet-async$/,
  /^react-icons(?:\/|$)/,
  /^react-router-dom$/,
  /^react-transition-group$/,
  /^bootstrap(?:\/|$)/,
  /^@fortawesome\//,
  /^lucide-react$/,
  /^typewriter-effect$/,
];
const sourceFiles = [];
const graph = new Map();
const violations = [];

function visitDirectory(directory) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    const entryPath = path.join(directory, entry.name);
    if (entry.isDirectory()) {
      visitDirectory(entryPath);
    } else if (
      entry.isFile() &&
      sourceExtensions.includes(path.extname(entry.name)) &&
      !/\.test\.[^.]+$/.test(entry.name)
    ) {
      sourceFiles.push(entryPath);
    }
  }
}

function resolveRelativeImport(importer, specifier) {
  const requestedPath = path.resolve(path.dirname(importer), specifier);
  const candidates = path.extname(requestedPath)
    ? [requestedPath]
    : [
        ...sourceExtensions.map((extension) => requestedPath + extension),
        requestedPath + ".css",
        requestedPath + ".json",
        requestedPath,
        ...sourceExtensions.map((extension) =>
          path.join(requestedPath, `index${extension}`),
        ),
      ];

  return candidates.find((candidate) => fs.existsSync(candidate));
}

function moduleLayer(filePath) {
  const relativePath = path.relative(sourceRoot, filePath).split(path.sep);
  return {
    section: relativePath[0],
    feature: relativePath[1],
    layer:
      relativePath[0] === "features" && relativePath.length === 3
        ? "public"
        : relativePath[2],
  };
}

function validateDependency(importer, dependency, specifier) {
  const from = moduleLayer(importer);
  const to = moduleLayer(dependency);

  if (from.section === "shared" && to.section !== "shared") {
    violations.push(`${specifier}: shared modules cannot depend on ${to.section}`);
  }

  if (from.section === "features" && to.section === "app") {
    violations.push(`${specifier}: features cannot depend on app modules`);
  }

  if (
    from.section === "features" &&
    to.section === "features" &&
    from.feature !== to.feature
  ) {
    violations.push(
      `${specifier}: ${from.feature} cannot depend on feature ${to.feature}`,
    );
  }

  if (from.section !== "features" || from.feature !== to.feature) {
    return;
  }

  if (from.layer === "presentation" && to.layer === "infrastructure") {
    violations.push(`${specifier}: presentation cannot depend on infrastructure`);
  }

  if (
    from.layer === "application" &&
    ["presentation", "infrastructure"].includes(to.layer)
  ) {
    violations.push(`${specifier}: application cannot depend on ${to.layer}`);
  }

  if (from.layer === "infrastructure" && to.layer === "presentation") {
    violations.push(`${specifier}: infrastructure cannot depend on ${to.layer}`);
  }

  if (
    from.layer === "infrastructure" &&
    to.layer === "application" &&
    !/(?:Port|Contract)\.(?:js|jsx|ts|tsx)$/.test(dependency)
  ) {
    violations.push(
      `${specifier}: infrastructure can depend only on application ports`,
    );
  }

  if (
    from.layer === "domain" &&
    !(
      (to.section === "shared" && to.layer === "domain") ||
      (to.section === "features" &&
        to.feature === from.feature &&
        to.layer === "domain")
    )
  ) {
    violations.push(`${specifier}: domain can depend only on shared domain modules`);
  }
}

function validateExternalDependency(filePath, specifier) {
  const { section, layer } = moduleLayer(filePath);

  if (section === "shared") {
    if (!presentationPackages.some((pattern) => pattern.test(specifier))) {
      violations.push(
        `${path.relative(sourceRoot, filePath)}: shared cannot import external integration ${specifier}`,
      );
    }
    return;
  }

  if (section !== "features") {
    return;
  }

  if (layer === "domain") {
    violations.push(
      `${path.relative(sourceRoot, filePath)}: domain cannot import ${specifier}`,
    );
  } else if (layer === "application" && specifier !== "react") {
    violations.push(
      `${path.relative(sourceRoot, filePath)}: application cannot import ${specifier}`,
    );
  } else if (
    layer === "presentation" &&
    !presentationPackages.some((pattern) => pattern.test(specifier))
  ) {
    violations.push(
      `${path.relative(sourceRoot, filePath)}: presentation cannot import external integration ${specifier}`,
    );
  }
}

visitDirectory(sourceRoot);

for (const filePath of sourceFiles) {
  const contents = fs.readFileSync(filePath, "utf8");
  const { section, layer } = moduleLayer(filePath);
  if (section === "features" && !featureLayers.has(layer)) {
    violations.push(
      `${path.relative(sourceRoot, filePath)}: organize code under a named feature layer`,
    );
  }

  const imports = new Set();
  const importPatterns = [/\bfrom\s*["']([^"']+)["']/g, /\bimport\s*["']([^"']+)["']/g];

  for (const pattern of importPatterns) {
    for (const match of contents.matchAll(pattern)) {
      imports.add(match[1]);
    }
  }

  const dependencies = [];
  for (const specifier of imports) {
    if (!specifier.startsWith(".")) {
      validateExternalDependency(filePath, specifier);
      continue;
    }

    const resolved = resolveRelativeImport(filePath, specifier);
    if (!resolved) {
      violations.push(
        `${path.relative(sourceRoot, filePath)}: unresolved import ${specifier}`,
      );
      continue;
    }

    if (!resolved.startsWith(`${sourceRoot}${path.sep}`)) {
      violations.push(
        `${path.relative(sourceRoot, filePath)}: local import escapes src (${specifier})`,
      );
      continue;
    }

    if (sourceExtensions.includes(path.extname(resolved))) {
      dependencies.push(resolved);
      validateDependency(filePath, resolved, specifier);
    }
  }

  graph.set(filePath, dependencies);
}

const visiting = new Set();
const visited = new Set();
function visitGraph(filePath, ancestry) {
  if (visiting.has(filePath)) {
    const cycle = [...ancestry, filePath]
      .map((item) => path.relative(sourceRoot, item))
      .join(" -> ");
    violations.push(`circular dependency: ${cycle}`);
    return;
  }
  if (visited.has(filePath)) return;

  visiting.add(filePath);
  for (const dependency of graph.get(filePath) || []) {
    visitGraph(dependency, [...ancestry, filePath]);
  }
  visiting.delete(filePath);
  visited.add(filePath);
}

for (const filePath of sourceFiles) {
  visitGraph(filePath, []);
}

if (violations.length > 0) {
  console.error("Architecture checks failed:");
  for (const violation of new Set(violations)) {
    console.error(`- ${violation}`);
  }
  process.exitCode = 1;
} else {
  console.log(`Architecture checks passed for ${sourceFiles.length} source modules.`);
}
