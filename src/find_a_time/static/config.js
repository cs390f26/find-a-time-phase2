const DEPLOY_URL = "http://<ALB-DNS-NAME>";
const API_BASE =
    location.hostname === "127.0.0.1" || location.hostname === "localhost"
    ? "http://127.0.0.1:5000/api"
    : DEPLOY_URL + "/api";