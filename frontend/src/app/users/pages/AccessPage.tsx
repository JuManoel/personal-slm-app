import { AccessForms } from "@/app/users/components/AccessForms"
import { useAccess } from "@/app/users/hooks/useAccess"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

export function AccessPage() {
  const access = useAccess()
  if (access.username) {
    return (
      <Card className="w-full max-w-md text-base">
        <CardHeader>
          <CardTitle>
            <h1>{access.username}</h1>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Button
            type="button"
            size="lg"
            className="min-h-12"
            disabled={access.pending}
            onClick={() => void access.signOut()}
          >
            Cerrar sesión
          </Button>
        </CardContent>
      </Card>
    )
  }
  return (
    <AccessForms
      pending={access.pending}
      failure={access.failure}
      onSignIn={access.signIn}
      onSignUp={access.signUp}
    />
  )
}
