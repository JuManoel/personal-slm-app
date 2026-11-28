---
name: react-patterns
description: >-
  React 19 patterns for this Vite SPA: hooks discipline, Suspense and error
  boundaries, forms, data fetching through feature hooks, state location, and
  accessibility-first composition. Use when writing or reviewing React
  components. Server Components, Next.js, and "use client" / "use server" are
  not instructions for this repo.
metadata:
  origin: ECC
  adaptedFor: vite-spa
---

# React Patterns

Idiomatic React 19 patterns for this repo: a Vite SPA. General React advice below applies. Next.js, React Server Components, and the `"use client"` / `"use server"` directives do not.

`frontend/src/app/` is not the Next.js App Router. Feature layout, who may import what, and where DI lives are in `AGENTS.md`.

This skill is adapted from ECC for this repo. Before updating from upstream, review the diff and preserve the Vite SPA and architecture guidance; do not overwrite local adaptations blindly.

## When to Activate

- Writing or modifying React function components, custom hooks, or component trees
- Reviewing JSX/TSX files
- Designing state shape or component composition
- Migrating class components or older `forwardRef`/`useEffect`-heavy code
- Choosing between local state, lifted state, context, and Zustand
- Implementing forms with client event handlers or controlled inputs
- Wiring data fetching through a feature hook and its service

## Core Principles

### 1. Render is a Pure Function of Props and State

```tsx
// Good: derive during render
function Cart({ items }: { items: CartItem[] }) {
  const total = items.reduce((sum, i) => sum + i.price * i.qty, 0);
  return <span>{formatMoney(total)}</span>;
}

// Bad: derived state stored separately
function Cart({ items }: { items: CartItem[] }) {
  const [total, setTotal] = useState(0);
  useEffect(() => {
    setTotal(items.reduce((sum, i) => sum + i.price * i.qty, 0));
  }, [items]);
  return <span>{formatMoney(total)}</span>;
}
```

Derived state in `useEffect` adds a render cycle, can desync, and obscures the data flow.

### 2. Side Effects Outside Render

Effects, mutations, network calls, and subscriptions live in event handlers or `useEffect` — never in the render body.

### 3. Composition Over Inheritance

React has no inheritance model for components. Compose with `children`, render props, or component props.

## Hooks Discipline

- Top-level only, never conditional
- Cleanup every subscription, interval, listener
- Functional updater (`setX(prev => prev + 1)`) when new state depends on old
- Default position: do not memoize — add `useMemo`/`useCallback` only when a profiler or a dependency chain proves it matters
- Extract a custom hook when it clarifies a responsibility or feature interface, even for one consumer, or when logic is reused; avoid abstraction without a benefit

## State Location Decision Tree

```
Used by one component?
  -> useState inside it

Used by parent + a few descendants?
  -> lift to nearest common ancestor

Used across distant branches AND low-frequency reads (theme, auth, locale)?
  -> React Context

High-frequency updates shared across the tree?
  -> Zustand, read and written from hooks (frontend/src/store/)

Loaded from the API?
  -> feature hook -> service. The page does not call the provider or the HTTP client.
```

Most pages do not need context or a global store. Resist abstraction until duplicated lifting becomes painful.

## This repo is a Vite SPA

Do not add Server Components, Server Actions, `"use client"`, `"use server"`, or `next/*`. Every component in `frontend/src/` is client UI. Data loading goes through the feature hook and its service, then the provider. Async server pages and database calls inside a component are the wrong shape here.

## Suspense + Error Boundaries

```tsx
<ErrorBoundary fallback={<ErrorView />}>
  <Suspense fallback={<UserSkeleton />}>
    <UserDetail id={id} />
  </Suspense>
</ErrorBoundary>
```

- Place Suspense boundaries close to the data, not at the route root — progressively reveal content
- Error Boundary remains a class API; use `react-error-boundary` for a hook-friendly wrapper
- A boundary catches errors thrown during render, lifecycle, and constructors of its children — NOT in event handlers or async code

## Forms

Submit from the client. Call an operation exposed by the feature hook (or passed down from it) from the submit handler; components do not call services directly. Validate before that call.

```tsx
export function UserForm({ onSave }: { onSave: (input: UserInput) => Promise<void> }) {
  const nameId = useId();
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = UserSchema.safeParse(Object.fromEntries(new FormData(event.currentTarget)));
    if (!parsed.success) {
      setError("Invalid input");
      return;
    }
    setPending(true);
    try {
      await onSave(parsed.data);
      setError(null);
    } catch {
      setError("Could not save. Please try again.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form onSubmit={onSubmit}>
      <label htmlFor={nameId}>Name (required)</label>
      <input id={nameId} name="name" autoComplete="name" required />
      <button type="submit" disabled={pending}>Save</button>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
```

Use a controlled input when the value drives other UI, formats on every keystroke, or implements real-time validation.

For multi-step forms, dynamic field arrays, or cross-field validation: use a library (React Hook Form, TanStack Form) if the project adds one. Roll-your-own state management for forms past trivial complexity is a maintenance trap.

## Data Fetching

| Need | Where it goes |
|---|---|
| Data for a screen | Feature hook calls the service. The service depends on the port. |
| Shared client cache, only if a library is added later | TanStack Query or SWR, still behind the hook |
| Real-time subscriptions | Server-Sent Events or WebSockets, behind the hook |
| One-off API operation | Feature hook -> service -> port -> provider; the provider uses the shared HTTP client. Handle failures even if the UI does not wait for the result. |

Avoid `useEffect` + `fetch` in a page or component for application data — race conditions, no cache, no retry. The page receives data from the hook.

## Composition Recipes

### Slot via `children`

```tsx
<Layout>
  <Header />
  <Main>{content}</Main>
</Layout>
```

### Named slots

```tsx
<Page header={<Nav />} sidebar={<Filters />}>
  <Results />
</Page>
```

### Compound components (shared state via Context)

```tsx
<Tabs defaultValue="profile">
  <Tabs.List>
    <Tabs.Trigger value="profile">Profile</Tabs.Trigger>
    <Tabs.Trigger value="settings">Settings</Tabs.Trigger>
  </Tabs.List>
  <Tabs.Panel value="profile"><Profile /></Tabs.Panel>
  <Tabs.Panel value="settings"><Settings /></Tabs.Panel>
</Tabs>
```

### Render prop / function-as-child

Useful when the parent needs to pass parameters to the rendered output:

```tsx
<DataLoader id={id}>
  {({ data, isLoading }) => isLoading ? <Spinner /> : <UserCard user={data} />}
</DataLoader>
```

Modern alternative: a hook (`useData(id)`) returning the same shape — usually cleaner. In this repo that hook lives under the feature and is the only thing the page calls.

## Performance

### When `React.memo` Actually Helps

Wrap a component in `React.memo` only when:

1. It re-renders frequently
2. Its props are usually the same between renders
3. Its render is measurably expensive

`React.memo` adds an equality check on every render. If props differ on most renders, the check is pure overhead.

### Avoiding Render Cascades

- Lift state down rather than up where possible
- Split context: one context per concern, so a change to `themeContext` does not re-render auth consumers
- Use `useSyncExternalStore` for external state libraries — required for safe concurrent rendering

### Lists

- Provide stable `key` props (database id, not array index)
- Consider virtualization for long lists when measurements show rendering or scrolling is costly; add a library such as `@tanstack/react-virtual` or `react-window` only if needed

## Accessibility-First Composition

- Always render semantic HTML (`<button>`, `<a>`, `<nav>`, `<main>`) before reaching for `role` attributes
- Every interactive element must be reachable by keyboard
- Form inputs need labels — `<label htmlFor>` or `aria-label` if visually labeled by an icon
- Manage focus on route changes and modal open/close
- Check components with Testing Library queries that reflect how a person uses the UI

## Routing

Client-side routing, if the app adds it, stays a separate concern. It does not change the feature layout in `AGENTS.md` and it does not introduce a server renderer.

## Out of Scope

- Next.js App Router, Route Handlers, Middleware, Parallel Routes, Server Actions, and RSC. Do not copy those patterns into this repo.
- React Native.

## Examples

### Custom hook for debounced search

The hook belongs to the feature. The page only renders what the hook returns.

```tsx
function useDebounce<T>(value: T, delay = 300): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(id);
  }, [value, delay]);
  return debounced;
}

function SearchBox() {
  const searchId = useId();
  const [query, setQuery] = useState("");
  const debounced = useDebounce(query, 300);
  const { data } = useSearch(debounced);
  return (
    <>
      <label htmlFor={searchId}>Search</label>
      <input id={searchId} type="search" value={query} onChange={(e) => setQuery(e.target.value)} />
      <Results items={data ?? []} />
    </>
  );
}
```

### Optimistic UI with React 19 `useOptimistic`

```tsx
import { startTransition, useId, useOptimistic, useState } from "react";

export function MessageList({ messages, onSend }: { messages: Message[]; onSend: (text: string) => Promise<void> }) {
  const messageId = useId();
  const [error, setError] = useState<string | null>(null);
  const [optimistic, addOptimistic] = useOptimistic(
    messages,
    (state, newMessage: Message) => [...state, newMessage],
  );

  function send(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = String(new FormData(event.currentTarget).get("text") ?? "").trim();
    if (!text) return;
    setError(null);
    startTransition(async () => {
      addOptimistic({ id: crypto.randomUUID(), text, sender: "me" });
      try {
        await onSend(text);
      } catch {
        setError("Could not send. Please try again.");
      }
    });
  }

  return (
    <>
      <ul>{optimistic.map((m) => <li key={m.id}>{m.text}</li>)}</ul>
      <form onSubmit={send}>
        <label htmlFor={messageId}>Message (required)</label>
        <input id={messageId} name="text" required />
        <button type="submit">Send</button>
      </form>
      {error && <p role="alert">{error}</p>}
    </>
  );
}
```

`onSend` is supplied by the feature hook and must update the authoritative `messages` state before its promise resolves. On failure the optimistic entry is rolled back and the input remains available for retry.

### Splitting context to avoid render cascades

```tsx
// Two contexts: one rarely changes, one frequently
const ThemeContext = createContext<Theme>("light");
const NotificationsContext = createContext<Notification[]>([]);

// A component that only consumes ThemeContext does NOT re-render when notifications change
```
