import type { LoginInput, RegisterInput } from "@/app/users/dtos/access"

export class AccessRejected extends Error {
  readonly code: string
  readonly fields: { [key: string]: string[] }

  constructor(code: string, fields: { [key: string]: string[] } = {}) {
    super(code)
    this.code = code
    this.fields = fields
  }
}

export type AccessPort = {
  register(input: RegisterInput): Promise<string>
  login(input: LoginInput): Promise<string>
  current(): Promise<string | null>
  logout(): Promise<void>
}
