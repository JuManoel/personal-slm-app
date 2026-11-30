import { endpoints } from "@/http/endpoints"
import { AccessRejected, type AccessPort } from "@/app/users/interface/access"
import { toLoginBody, toRegisterBody } from "@/app/users/mappers/access"
import type { LoginInput, RegisterInput } from "@/app/users/dtos/access"
import {
  deleteJson,
  getJson,
  postJson,
  type HttpResult,
  type JsonValue,
} from "@/http/httpClient"

export const httpAccess: AccessPort = {
  register(input: RegisterInput): Promise<string> {
    return postJson(endpoints.users.accounts.create(), toRegisterBody(input)).then((result) => {
      if (result.status === 201) return readUsername(result.body)
      throw rejected(result)
    })
  },
  login(input: LoginInput): Promise<string> {
    return postJson(endpoints.users.sessions.create(), toLoginBody(input)).then((result) => {
      if (result.status === 200) return readUsername(result.body)
      throw rejected(result)
    })
  },
  current(): Promise<string | null> {
    return getJson(endpoints.users.sessions.current()).then((result) => {
      if (result.status === 200) return readUsername(result.body)
      if (result.status === 401) return null
      throw rejected(result)
    })
  },
  logout(): Promise<void> {
    return deleteJson(endpoints.users.sessions.current()).then((result) => {
      if (result.status === 204) return
      throw rejected(result)
    })
  },
}

function readUsername(body: JsonValue | null): string {
  if (body === null || typeof body !== "object" || Array.isArray(body)) {
    throw new AccessRejected("invalid_response")
  }
  const username = body.username
  if (typeof username !== "string" || username === "") {
    throw new AccessRejected("invalid_response")
  }
  return username
}

function rejected(result: HttpResult): AccessRejected {
  const body = result.body
  if (body === null || typeof body !== "object" || Array.isArray(body)) {
    return new AccessRejected("invalid_response")
  }
  const code = typeof body.code === "string" ? body.code : "invalid_response"
  return new AccessRejected(code, readFields(body.fields))
}

function readFields(value: JsonValue | undefined): { [key: string]: string[] } {
  if (value === undefined || value === null || typeof value !== "object" || Array.isArray(value)) {
    return {}
  }
  const fields: { [key: string]: string[] } = {}
  for (const [key, item] of Object.entries(value)) {
    if (!Array.isArray(item)) continue
    const codes = item.filter((code): code is string => typeof code === "string")
    if (codes.length > 0) fields[key] = codes
  }
  return fields
}
