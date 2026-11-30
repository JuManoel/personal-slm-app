import { useEffect, useState } from "react"
import type { LoginInput, RegisterInput } from "@/app/users/dtos/access"
import { AccessRejected } from "@/app/users/interface/access"
import { accessService } from "@/di/users"
import { useSessionStore } from "@/store/session"

export function useAccess() {
  const username = useSessionStore((state) => state.username)
  const setUsername = useSessionStore((state) => state.setUsername)
  const [pending, setPending] = useState(false)
  const [failure, setFailure] = useState<AccessRejected | null>(null)

  useEffect(() => {
    let active = true
    void accessService
      .current()
      .then((name) => {
        if (active) setUsername(name)
      })
      .catch(() => {
        if (active) setUsername(null)
      })
    return () => {
      active = false
    }
  }, [setUsername])

  async function signUp(input: RegisterInput): Promise<void> {
    await run(async () => setUsername(await accessService.register(input)))
  }

  async function signIn(input: LoginInput): Promise<void> {
    await run(async () => setUsername(await accessService.login(input)))
  }

  async function signOut(): Promise<void> {
    await run(async () => {
      await accessService.logout()
      setUsername(null)
    })
  }

  async function run(action: () => Promise<void>): Promise<void> {
    setPending(true)
    setFailure(null)
    try {
      await action()
    } catch (error) {
      setFailure(
        error instanceof AccessRejected
          ? error
          : new AccessRejected("invalid_response"),
      )
    } finally {
      setPending(false)
    }
  }

  return { username, pending, failure, signUp, signIn, signOut }
}
