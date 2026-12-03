
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL;

async function request<T>(
  endpoint: string,
  method: string,
  body?: unknown
): Promise<T> {
  if (!API_BASE_URL) {
    throw new Error("API URL belum dikonfigurasi");
  }

  // 1. Ambil JWT dari browser storage
  const token =
    typeof window !== "undefined"
      ? sessionStorage.getItem("access_token") ||
        localStorage.getItem("access_token")
      : null;

  // 2. Siapkan headers
  const headers = new Headers();

  headers.set("Accept", "application/json");

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  // 3. Siapkan body request
  let requestBody: BodyInit | undefined;

  if (body instanceof FormData) {
    requestBody = body;
  } else if (body !== undefined) {
    headers.set("Content-Type", "application/json");
    requestBody = JSON.stringify(body);
  }

  // 4. Kirim request ke backend
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method,
    headers,
    body: requestBody,
  });

  // 5. Ambil response
  const contentType = response.headers.get("content-type");

  const result = contentType?.includes("application/json")
    ? await response.json()
    : await response.text();

  // 6. Tangani token expired atau tidak valid
  if (response.status === 401) {
    if (typeof window !== "undefined") {
      sessionStorage.removeItem("access_token");
      localStorage.removeItem("access_token");

      window.location.href = "/signin";
    }

    throw new Error("Sesi login berakhir. Silakan login kembali.");
  }

  // 7. Tangani error lainnya
  if (!response.ok) {
    const errorMessage =
      typeof result === "object" && result !== null && "detail" in result
        ? String(result.detail)
        : "Terjadi kesalahan pada server";

    throw new Error(errorMessage);
  }

  return result as T;
}

// HTTP GET
export const api = {
  get: <T>(endpoint: string) =>
    request<T>(endpoint, "GET"),

  // HTTP POST
  post: <T>(endpoint: string, body?: unknown) =>
    request<T>(endpoint, "POST", body),

  // HTTP PUT
  put: <T>(endpoint: string, body?: unknown) =>
    request<T>(endpoint, "PUT", body),

  // HTTP DELETE
  delete: <T>(endpoint: string) =>
    request<T>(endpoint, "DELETE"),
};
