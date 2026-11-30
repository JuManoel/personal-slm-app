import { useEffect, useId, useState, type FormEvent, type ReactNode } from "react"
import { Eye, EyeOff } from "lucide-react"
import type { LoginInput, RegisterInput } from "@/app/users/dtos/access"
import {
  birthDateIssues,
  latestBirthDate,
  passwordIssues,
  usernameIssues,
} from "@/app/users/components/credentials"
import type { AccessRejected } from "@/app/users/interface/access"
import { invalidCredentialsMessage, messageFor } from "@/app/users/components/messages"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  Field,
  FieldDescription,
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field"
import { Input } from "@/components/ui/input"

type Mode = "login" | "register"

type AccessFormsProps = {
  pending: boolean
  failure: AccessRejected | null
  onSignIn: (input: LoginInput) => Promise<void>
  onSignUp: (input: RegisterInput) => Promise<void>
}

export function AccessForms({
  pending,
  failure,
  onSignIn,
  onSignUp,
}: AccessFormsProps) {
  const [mode, setMode] = useState<Mode>("login")
  if (mode === "login") {
    return (
      <AccessCard
        title="Entrar"
        description="Usa el nombre y la contraseña de tu cuenta."
      >
        <LoginForm
          pending={pending}
          failure={failure}
          onSubmit={onSignIn}
        />
        <Button
          type="button"
          variant="ghost"
          className="min-h-12 w-full text-[color:var(--text)] hover:text-[color:var(--text)]"
          onClick={() => setMode("register")}
        >
          ¿Aún no tienes cuenta? Créala.
        </Button>
      </AccessCard>
    )
  }
  return (
    <AccessCard
      title="Crear cuenta"
      description="El nombre, la contraseña y la fecha de nacimiento quedan en tu cuenta."
    >
      <RegisterForm
        pending={pending}
        failure={failure}
        onSubmit={onSignUp}
      />
      <Button
        type="button"
        variant="ghost"
        className="min-h-12 w-full text-[color:var(--text)] hover:text-[color:var(--text)]"
        onClick={() => setMode("login")}
      >
        Ya tengo cuenta
      </Button>
    </AccessCard>
  )
}

function LoginForm({
  pending,
  failure,
  onSubmit,
}: {
  pending: boolean
  failure: AccessRejected | null
  onSubmit: (input: LoginInput) => Promise<void>
}) {
  const usernameId = useId()
  const passwordId = useId()
  const [issues, setIssues] = useState<{ [name: string]: string[] }>({})
  const formError =
    failure?.code === "invalid_credentials" ? invalidCredentialsMessage() : ""

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const username = valueOf(form, "username")
    const password = valueOf(form, "password")
    const next = {
      username: usernameIssues(username),
      password: password === "" ? ["too_short"] : [],
    }
    setIssues(next)
    const valid = applyField(form, "username", next.username) &&
      applyField(form, "password", next.password)
    if (!valid) {
      focusFirstInvalid(form)
      return
    }
    await onSubmit({ username, password })
  }

  return (
    <form className="flex flex-col gap-5" noValidate onSubmit={(event) => void submit(event)}>
      {formError ? (
        <p role="alert" className="text-sm text-destructive">
          {formError}
        </p>
      ) : null}
      <FieldGroup>
        <UsernameField id={usernameId} codes={codesFor(issues, failure, "username")} />
        <PasswordField
          id={passwordId}
          autoComplete="current-password"
          codes={codesFor(issues, failure, "password")}
        />
      </FieldGroup>
      <Button type="submit" size="lg" className="min-h-12" disabled={pending}>
        Entrar
      </Button>
    </form>
  )
}

function RegisterForm({
  pending,
  failure,
  onSubmit,
}: {
  pending: boolean
  failure: AccessRejected | null
  onSubmit: (input: RegisterInput) => Promise<void>
}) {
  const usernameId = useId()
  const passwordId = useId()
  const birthId = useId()
  const [latest, setLatest] = useState<string | null>(null)
  const [issues, setIssues] = useState<{ [name: string]: string[] }>({})

  useEffect(() => {
    let active = true
    void latestBirthDate().then((value) => {
      if (active) setLatest(value)
    })
    return () => {
      active = false
    }
  }, [])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const username = valueOf(form, "username")
    const password = valueOf(form, "password")
    const birthDate = valueOf(form, "birth_date")
    const next = {
      username: usernameIssues(username),
      password: passwordIssues(password),
      birth_date: birthDateIssues(birthDate, latest),
    }
    setIssues(next)
    const valid =
      applyField(form, "username", next.username) &&
      applyField(form, "password", next.password) &&
      applyField(form, "birth_date", next.birth_date)
    if (!valid) {
      focusFirstInvalid(form)
      return
    }
    await onSubmit({ username, password, birthDate })
  }

  return (
    <form className="flex flex-col gap-5" noValidate onSubmit={(event) => void submit(event)}>
      <FieldGroup>
        <UsernameField id={usernameId} codes={codesFor(issues, failure, "username")} />
        <PasswordField
          id={passwordId}
          autoComplete="new-password"
          codes={codesFor(issues, failure, "password")}
        />
        <BirthDateField
          id={birthId}
          latest={latest}
          codes={codesFor(issues, failure, "birth_date")}
        />
      </FieldGroup>
      <Button type="submit" size="lg" className="min-h-12" disabled={pending}>
        Crear cuenta
      </Button>
    </form>
  )
}

function UsernameField({ id, codes }: { id: string; codes: string[] }) {
  const errorId = `${id}-error`
  const hintId = `${id}-hint`
  const codesText = codes.map((code) => messageFor("username", code)).join(" ")
  return (
    <Field data-invalid={codes.length > 0 ? true : undefined}>
      <FieldLabel htmlFor={id}>Nombre de usuario</FieldLabel>
      <Input
        id={id}
        name="username"
        className="min-h-12 text-base md:text-base"
        autoComplete="username"
        autoCapitalize="none"
        autoCorrect="off"
        spellCheck={false}
        required
        minLength={3}
        maxLength={32}
        aria-invalid={codes.length > 0 ? "true" : "false"}
        aria-describedby={`${hintId} ${errorId}`}
      />
      <FieldDescription id={hintId}>
        De 3 a 32 letras, números o guion bajo.
      </FieldDescription>
      <FieldError id={errorId}>
        {codesText}
      </FieldError>
    </Field>
  )
}

function PasswordField({
  id,
  autoComplete,
  codes,
}: {
  id: string
  autoComplete: "current-password" | "new-password"
  codes: string[]
}) {
  const [visible, setVisible] = useState(false)
  const errorId = `${id}-error`
  const hintId = `${id}-hint`
  const codesText = codes.map((code) => messageFor("password", code)).join(" ")
  return (
    <Field data-invalid={codes.length > 0 ? true : undefined}>
      <FieldLabel htmlFor={id}>Contraseña</FieldLabel>
      <div className="flex gap-2">
        <Input
          id={id}
          name="password"
          className="min-h-12 text-base md:text-base"
          type={visible ? "text" : "password"}
          autoComplete={autoComplete}
          required
          maxLength={128}
          aria-invalid={codes.length > 0 ? "true" : "false"}
          aria-describedby={`${hintId} ${errorId}`}
        />
        <Button
          type="button"
          variant="outline"
          className="min-h-12 min-w-12"
          aria-pressed={visible}
          aria-label={visible ? "Ocultar contraseña" : "Mostrar contraseña"}
          onClick={() => setVisible((current) => !current)}
        >
          {visible ? <EyeOff data-icon /> : <Eye data-icon />}
        </Button>
      </div>
      <FieldDescription id={hintId}>
        Mínimo 8 caracteres, con mayúscula, minúscula, número y un signo. Sin espacios.
      </FieldDescription>
      <FieldError id={errorId}>
        {codesText}
      </FieldError>
    </Field>
  )
}

function BirthDateField({
  id,
  latest,
  codes,
}: {
  id: string
  latest: string | null
  codes: string[]
}) {
  const errorId = `${id}-error`
  const hintId = `${id}-hint`
  const codesText = codes.map((code) => messageFor("birth_date", code)).join(" ")
  return (
    <Field data-invalid={codes.length > 0 ? true : undefined}>
      <FieldLabel htmlFor={id}>Fecha de nacimiento</FieldLabel>
      <Input
        id={id}
        name="birth_date"
        className="min-h-12 text-base md:text-base"
        type="date"
        autoComplete="bday"
        required
        max={latest ?? undefined}
        aria-invalid={codes.length > 0 ? "true" : "false"}
        aria-describedby={`${hintId} ${errorId}`}
      />
      <FieldDescription id={hintId}>
        Se guarda como fecha, sin hora ni zona.
      </FieldDescription>
      <FieldError id={errorId}>
        {codesText}
      </FieldError>
    </Field>
  )
}

function AccessCard({
  title,
  description,
  children,
}: {
  title: string
  description: string
  children: ReactNode
}) {
  return (
    <Card className="w-full max-w-md text-base">
      <CardHeader>
        <CardTitle>
          <h1>{title}</h1>
        </CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">{children}</CardContent>
    </Card>
  )
}

function codesFor(
  issues: { [name: string]: string[] },
  failure: AccessRejected | null,
  name: "username" | "password" | "birth_date",
): string[] {
  return [...(issues[name] ?? []), ...(failure?.fields[name] ?? [])]
}

function valueOf(form: HTMLFormElement, name: string): string {
  const field = form.elements.namedItem(name)
  if (field instanceof HTMLInputElement) return field.value
  return ""
}

function applyField(
  form: HTMLFormElement,
  name: "username" | "password" | "birth_date",
  issues: string[],
): boolean {
  const field = form.elements.namedItem(name)
  if (!(field instanceof HTMLInputElement)) return false
  field.setCustomValidity(issues.length === 0 ? "" : messageFor(name, issues[0]))
  return issues.length === 0
}

function focusFirstInvalid(form: HTMLFormElement) {
  const inputs = [...form.querySelectorAll("input")]
  const invalid = inputs.find(
    (input) => !input.validity.valid || input.matches(":user-invalid"),
  )
  invalid?.focus()
}
