import type { LoginInput, RegisterInput } from "@/app/users/dtos/access"

export function toRegisterBody(input: RegisterInput): { [key: string]: string } {
  return {
    username: input.username,
    password: input.password,
    birth_date: input.birthDate,
  }
}

export function toLoginBody(input: LoginInput): { [key: string]: string } {
  return {
    username: input.username,
    password: input.password,
  }
}
