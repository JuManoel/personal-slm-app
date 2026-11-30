export const endpoints = {
  users: {
    accounts: {
      create: (): string => "/api/accounts",
    },
    sessions: {
      create: (): string => "/api/sessions",
      current: (): string => "/api/sessions/current",
    },
  },
}
