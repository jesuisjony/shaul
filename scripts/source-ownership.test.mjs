import test from "node:test"
import assert from "node:assert/strict"
import { audit } from "./source-ownership.mjs"

test("distinguish repeated declarations from citations and deduplicate within a note", () => {
  const files = [
    ["a", "---\nsource_ids: ['youtube:a-b', 'youtube:a-b']\n---\nyoutube:a-b"],
    ["b", "---\r\nsource_id: youtube:a-b\r\n---\r\n"],
    ["c", "youtube:a-b youtube:single"],
  ]
  assert.deepEqual(audit(files), [
    { id: "youtube:a-b", declared: ["a", "b"], referenceOnly: ["c"] },
  ])
})
