import { readFileSync } from "node:fs"
import { execFileSync } from "node:child_process"
import { pathToFileURL } from "node:url"
import { load, JSON_SCHEMA } from "js-yaml"

export function audit(files) {
  const rows = new Map()
  for (const [path, text] of files) {
    const ids = new Set(text.match(/youtube:[\w-]+/g))
    if (!ids.size) continue
    const header = text.match(/^---\r?\n([\s\S]*?)^---\s*$/m)
    const data = text.startsWith("---") && header ? load(header[1], { schema: JSON_SCHEMA }) : {}
    const declared = new Set([data?.source_id, data?.source_ids].flat())
    for (const id of ids) {
      if (!rows.has(id)) rows.set(id, { id, declared: [], referenceOnly: [] })
      rows.get(id)[declared.has(id) ? "declared" : "referenceOnly"].push(path)
    }
  }
  return [...rows.values()].filter((row) => row.declared.length + row.referenceOnly.length > 1)
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const paths = execFileSync("git", ["ls-files", "-z", "content/*.md"], { encoding: "utf8" })
    .split("\0")
    .filter(Boolean)
  const rows = audit(paths.map((path) => [path, readFileSync(path, "utf8")]))
  console.log(
    JSON.stringify(
      { conflicts: rows.filter((row) => row.declared.length > 1).length, rows },
      null,
      2,
    ),
  )
}
