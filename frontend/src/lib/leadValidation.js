const PLACEHOLDER_DOMAINS = new Set([
  "example.com",
  "example.org",
  "example.net",
  "test.com",
  "invalid",
  "localhost",
]);

const RESERVED_SUFFIXES = [
  ".example",
  ".invalid",
  ".test",
  ".localhost",
  ".local",
];

export const isPlaceholderEmail = (email) => {
  const domain = email.trim().toLowerCase().split("@").pop();

  return (
    PLACEHOLDER_DOMAINS.has(domain) ||
    RESERVED_SUFFIXES.some((suffix) => domain.endsWith(suffix))
  );
};