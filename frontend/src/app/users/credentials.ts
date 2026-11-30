export function usernameIssues(value: string): string[] {
  const trimmed = value.trim()
  if (trimmed === "") return ["empty"]
  const issues: string[] = []
  if ([...trimmed].length < 3) issues.push("too_short")
  if ([...trimmed].length > 32) issues.push("too_long")
  if ([...trimmed].some((character) => !isUsernameCharacter(character))) {
    issues.push("invalid_characters")
  }
  return issues
}

export function passwordIssues(value: string): string[] {
  const characters = [...value]
  const issues: string[] = []
  if (characters.length < 8) issues.push("too_short")
  if (characters.length > 128) issues.push("too_long")
  if (characters.some((character) => /\s/u.test(character))) {
    issues.push("contains_whitespace")
  }
  if (!characters.some((character) => isUpper(character))) {
    issues.push("missing_uppercase")
  }
  if (!characters.some((character) => isLower(character))) {
    issues.push("missing_lowercase")
  }
  if (!characters.some((character) => /\p{Nd}/u.test(character))) {
    issues.push("missing_digit")
  }
  if (
    !characters.some(
      (character) =>
        !/\p{L}/u.test(character) &&
        !/\p{Nd}/u.test(character) &&
        !/\s/u.test(character),
    )
  ) {
    issues.push("missing_special")
  }
  return issues
}

export function birthDateIssues(
  value: string,
  latest: string | null,
): string[] {
  if (value.trim() === "") return ["required"]
  if (!/^\d{4}-\d{2}-\d{2}$/u.test(value)) return ["invalid"]
  const [year, month, day] = value.split("-").map((part) => Number(part))
  const parsed = new Date(Date.UTC(year, month - 1, day))
  const same =
    parsed.getUTCFullYear() === year &&
    parsed.getUTCMonth() === month - 1 &&
    parsed.getUTCDate() === day
  if (!same) return ["invalid"]
  if (latest !== null && value > latest) return ["in_the_future"]
  return []
}

type Calendar = {
  Now: {
    plainDateISO: () => {
      toString: () => string
      add: (duration: { days: number }) => { toString: () => string }
    }
  }
}

export async function latestBirthDate(): Promise<string | null> {
  try {
    const calendar = await loadCalendar()
    return calendar.Now.plainDateISO().add({ days: 1 }).toString()
  } catch {
    return null
  }
}

async function loadCalendar(): Promise<Calendar> {
  const host = globalThis as { Temporal?: Calendar }
  if (host.Temporal) return host.Temporal
  const polyfill = await import("temporal-polyfill")
  return polyfill.Temporal
}

function isUsernameCharacter(character: string): boolean {
  return character === "_" || /\p{L}|\p{N}/u.test(character)
}

function isUpper(character: string): boolean {
  return character.toUpperCase() !== character.toLowerCase() && character === character.toUpperCase()
}

function isLower(character: string): boolean {
  return character.toUpperCase() !== character.toLowerCase() && character === character.toLowerCase()
}
