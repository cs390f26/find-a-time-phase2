const DEPLOY_URL = "http://dempseyf.moraviancs.click";
const API_BASE = 
    location.hostname === "127.0.0.1" || location.hostname === "localhost"
    ? "http://127.0.0.1"
    : DEPLOY_URL;