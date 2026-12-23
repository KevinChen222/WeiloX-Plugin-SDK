// The sandbox supplies these types without the DOM or Node globals.
interface URLSearchParams {
  get(name: string): string | null;
  set(name: string, value: string): void;
  toString(): string;
}

interface URL {
  href: string;
  searchParams: URLSearchParams;
  toString(): string;
}
