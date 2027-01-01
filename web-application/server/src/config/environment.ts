import { config as loadDotEnv } from "dotenv";
import { fileURLToPath } from "node:url";

loadDotEnv({ path: fileURLToPath(new URL("../../../.env", import.meta.url)) });
