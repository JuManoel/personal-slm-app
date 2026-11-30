import { render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { beforeEach, describe, expect, it, vi } from "vitest"
import { AccessPage } from "@/app/users/pages/AccessPage"
import { useSessionStore } from "@/store/session"

describe("AccessPage", () => {
  beforeEach(() => {
    useSessionStore.setState({ username: null })
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        Response.json({ code: "unauthenticated" }, { status: 401 }),
      ),
    )
  })

  it("opens account creation from the login screen", async () => {
    const user = userEvent.setup()
    render(<AccessPage />)
    expect(
      screen.getByRole("button", { name: "¿Aún no tienes cuenta? Créala." }),
    ).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Entrar" })).toBeInTheDocument()
    await user.click(
      screen.getByRole("button", { name: "¿Aún no tienes cuenta? Créala." }),
    )
    expect(screen.getByLabelText("Fecha de nacimiento")).toBeInTheDocument()
    expect(
      screen.getByRole("button", { name: "Crear cuenta" }),
    ).toBeInTheDocument()
    await user.click(screen.getByRole("button", { name: "Ya tengo cuenta" }))
    expect(screen.getByRole("button", { name: "Entrar" })).toBeInTheDocument()
  })
})
