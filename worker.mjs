const api = "https://lowrefusal.com/v1";
const secret = "api-key";

async function get(path, signal, key) {
  const headers = key ? { Authorization: `Bearer ${key}` } : {};
  const response = await fetch(api + path, {
    headers,
    redirect: "error",
    signal: AbortSignal.any([signal, AbortSignal.timeout(8000)]),
  });
  if (response.status === 401) {
    throw new Error("The key is invalid, disabled, or expired.");
  }
  if (response.status === 403) {
    throw new Error("This device may be outside the key's allowed IP range.");
  }
  if (!response.ok) {
    throw new Error(`LowRefusal returned HTTP ${response.status}.`);
  }
  return response.json();
}

function failure(error) {
  return { error: error.name === "TimeoutError"
    ? "LowRefusal took too long to respond."
    : error.message || "Could not connect to LowRefusal." };
}

async function verify(signal, key) {
  const account = await get("/me", signal, key);
  if (account.object !== "account" || !Number.isFinite(account.available_usd)) {
    throw new Error("LowRefusal returned an unexpected account response.");
  }
  return account.available_usd;
}

export default function activate(orca) {
  orca.panels.handle("lowrefusal.models", async (_, { signal }) => {
    try {
      const { data } = await get("/models", signal);
      return { models: data.map(model => ({
        id: model.id,
        title: model.name || model.id,
        context: model.context_window,
        vision: model.supports_vision === true,
      })) };
    } catch (error) {
      return failure(error);
    }
  });

  orca.panels.handle("lowrefusal.account", async (_, { signal }) => {
    let key;
    try {
      key = await orca.secrets.get(secret);
      if (!key) return { saved: false };
      return { saved: true, available: await verify(signal, key) };
    } catch (error) {
      return key ? { saved: true, ...failure(error) } : failure(error);
    }
  });

  orca.panels.handle("lowrefusal.saveKey", async ({ key }, { signal }) => {
    if (typeof key !== "string" || !/^[!-~]{12,256}$/.test(key)) {
      return { error: "Enter a valid LowRefusal API key." };
    }
    try {
      const available = await verify(signal, key);
      await orca.secrets.set(secret, key);
      return { saved: true, available };
    } catch (error) {
      return failure(error);
    }
  });

  orca.panels.handle("lowrefusal.removeKey", async () => {
    try {
      await orca.secrets.delete(secret);
      return { saved: false };
    } catch (error) {
      return failure(error);
    }
  });
}
