import type { AccessPort } from "@/app/users/interface/access"
import type { LoginInput, RegisterInput } from "@/app/users/dtos/access"

export function createAccessService(port: AccessPort) {
  return {
    register(input: RegisterInput): Promise<string> {
      return port.register(input)
    },
    login(input: LoginInput): Promise<string> {
      return port.login(input)
    },
    current(): Promise<string | null> {
      return port.current()
    },
    logout(): Promise<void> {
      return port.logout()
    },
  }
}

export type AccessService = ReturnType<typeof createAccessService>
