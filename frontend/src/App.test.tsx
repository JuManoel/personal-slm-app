import { render, screen } from "@testing-library/react"
import { beforeEach, describe, expect, it, vi } from "vitest"
import App from "./App.tsx"
import { useSessionStore } from "@/store/session"

describe("App", () => {
  beforeEach(() => {
    useSessionStore.setState({ username: null })
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        Response.json({ code: "unauthenticated" }, { status: 401 }),
      ),
    )
  })

  it("shows the access screen", () => {
    render(<App />)
    expect(
      screen.getByRole("button", { name: "¿Aún no tienes cuenta? Créala." }),
    ).toBeInTheDocument()
  })
})
