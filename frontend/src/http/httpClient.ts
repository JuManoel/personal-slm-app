export type JsonValue =
  | string
  | number
  | boolean
  | null
  | JsonValue[]
  | { [key: string]: JsonValue }

export type HttpResult = {
  status: number
  body: JsonValue | null
}

export async function postJson(
  path: string,
  body: { [key: string]: string },
): Promise<HttpResult> {
  return send(path, "POST", body)
}

export async function getJson(path: string): Promise<HttpResult> {
  return send(path, "GET")
}

export async function deleteJson(path: string): Promise<HttpResult> {
  return send(path, "DELETE")
}

async function send(
  path: string,
  method: "GET" | "POST" | "DELETE",
  body?: { [key: string]: string },
): Promise<HttpResult> {
  const response = await fetch(path, {
    method,
    credentials: "include",
    headers: body ? { "content-type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  })
  const text = await response.text()
  return { status: response.status, body: text === "" ? null : parseJson(text) }
}

function parseJson(text: string): JsonValue {
  return narrow(JSON.parse(text) as JsonValue)
}

function narrow(value: JsonValue): JsonValue {
  if (
    value === null ||
    typeof value === "string" ||
    typeof value === "number" ||
    typeof value === "boolean"
  ) {
    return value
  }
  if (Array.isArray(value)) {
    return value.map((item) => narrow(item))
  }
  if (typeof value === "object") {
    const record: { [key: string]: JsonValue } = {}
    for (const [key, item] of Object.entries(value)) {
      record[key] = narrow(item)
    }
    return record
  }
  throw new Error("invalid json")
}
