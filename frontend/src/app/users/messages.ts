const usernameMessages: { [code: string]: string } = {
  empty: "Escribe un nombre de usuario.",
  too_short: "El nombre necesita al menos 3 caracteres.",
  too_long: "El nombre admite como máximo 32 caracteres.",
  invalid_characters: "Usa letras, números o guion bajo.",
  username_taken: "Ese nombre ya está en uso.",
}

const passwordMessages: { [code: string]: string } = {
  too_short: "La contraseña necesita al menos 8 caracteres.",
  too_long: "La contraseña admite como máximo 128 caracteres.",
  contains_whitespace: "La contraseña no puede incluir espacios.",
  missing_uppercase: "Añade una mayúscula.",
  missing_lowercase: "Añade una minúscula.",
  missing_digit: "Añade un número.",
  missing_special: "Añade un carácter especial.",
}

const birthDateMessages: { [code: string]: string } = {
  required: "Indica la fecha de nacimiento.",
  invalid: "Esa fecha no existe.",
  in_the_future: "La fecha no puede ser posterior a mañana.",
}

type FieldName = "username" | "password" | "birth_date"

export function messageFor(field: FieldName, code: string): string {
  switch (field) {
    case "username":
      return usernameMessages[code] ?? "Revisa este campo."
    case "password":
      return passwordMessages[code] ?? "Revisa este campo."
    case "birth_date":
      return birthDateMessages[code] ?? "Revisa este campo."
    default: {
      const unexpected: never = field
      return unexpected
    }
  }
}

export function invalidCredentialsMessage(): string {
  return "El nombre o la contraseña no son correctos."
}
