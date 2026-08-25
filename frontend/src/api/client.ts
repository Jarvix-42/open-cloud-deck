import type { ApiProblem, Ec2InstanceList, Health, PluginList } from "./types";

const API_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1").replace(
  /\/$/,
  "",
);
const ROOT_URL = API_URL.replace(/\/api\/v1$/, "");

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly code?: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(url: string): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, {
      headers: { Accept: "application/json" },
      credentials: "include",
    });
  } catch {
    throw new ApiError("The OpenCloudDeck API is not reachable.", 0, "network_error");
  }

  if (!response.ok) {
    const problem = (await response.json().catch(() => ({}))) as ApiProblem;
    throw new ApiError(
      problem.detail ?? `The API returned ${response.status}.`,
      response.status,
      problem.code,
    );
  }
  return (await response.json()) as T;
}

export const api = {
  health: () => request<Health>(`${ROOT_URL}/health`),
  plugins: () => request<PluginList>(`${API_URL}/plugins`),
  ec2Instances: (region?: string) =>
    request<Ec2InstanceList>(
      `${API_URL}/ec2/instances${region ? `?region=${encodeURIComponent(region)}` : ""}`,
    ),
};

