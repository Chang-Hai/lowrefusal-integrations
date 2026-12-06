import type { PluginServerContext } from "@getpaseo/plugin/server";
import {
  balanceToneFromRemaining,
  toneFromUsedPct,
  unavailable,
  usedPctOf,
  type UsageReport,
} from "@getpaseo/plugin/server/usage";
import { z } from "zod";

const accountURL = "https://lowrefusal.com/v1/me";
const selection = z.object({ account: z.literal("daemon") }).strict();
const account = z.object({
  object: z.literal("account"),
  available_usd: z.number(),
  tier: z.string(),
  concurrency_limit: z.number().int().nonnegative(),
  current_concurrency: z.number().int().nonnegative(),
  requests_per_minute: z.number().int().nonnegative(),
});

export async function fetchUsage(
  input: unknown,
  request: typeof fetch = fetch,
  key = process.env.LOWREFUSAL_API_KEY,
): Promise<UsageReport> {
  selection.parse(input);
  key = key?.trim();
  if (!key) return { status: "error", error: "Set LOWREFUSAL_API_KEY on the Paseo daemon." };
  const response = await request(accountURL, {
    headers: { Authorization: `Bearer ${key}`, Accept: "application/json" },
    redirect: "error",
    signal: AbortSignal.timeout(8000),
  });
  if (response.status === 401 || response.status === 403) {
    return unavailable({ kind: "rejected", status: response.status });
  }
  if (!response.ok) {
    return { status: "error", error: `LowRefusal account lookup failed (HTTP ${response.status}).` };
  }
  const data = account.safeParse(await response.json());
  if (!data.success) {
    return { status: "error", error: "Unexpected LowRefusal account response." };
  }
  const { available_usd, tier, concurrency_limit, current_concurrency, requests_per_minute } = data.data;
  const used = usedPctOf(current_concurrency, concurrency_limit);
  return {
    status: "available",
    planLabel: tier,
    balances: [{
      id: "credit",
      label: "Available API credit",
      remaining: available_usd,
      unit: "usd",
      tone: balanceToneFromRemaining(available_usd),
    }],
    windows: used === null ? [] : [{
      id: "concurrency",
      label: "Concurrent requests",
      summary: false,
      usedPct: used,
      remainingPct: Math.max(0, 100 - used),
      tone: toneFromUsedPct(used),
    }],
    details: [
      { id: "slots", label: "Active requests", value: `${current_concurrency} / ${concurrency_limit}` },
      { id: "rpm", label: "Per-minute limit", value: `${requests_per_minute} RPM` },
    ],
  };
}

export default function activate(server: PluginServerContext) {
  server.registerUsageSource({
    id: "lowrefusal",
    label: "LowRefusal",
    input: selection,
    async discover(scope) {
      if (scope.kind !== "global" || !process.env.LOWREFUSAL_API_KEY?.trim()) return [];
      return [{ key: "daemon", label: "LowRefusal API account", input: { account: "daemon" } }];
    },
    fetch: fetchUsage,
  });
  return () => {};
}
