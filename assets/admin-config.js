/* Browser-safe configuration only.
 * SUPABASE_ANON_KEY is a public anon/publishable key, never a service-role key.
 * The API verifies the signed-in user's role on every protected request.
 */
window.SRIDHA_ADMIN_CONFIG = Object.freeze({
  SUPABASE_URL: "",
  SUPABASE_ANON_KEY: "",
  API_BASE_URL: ""
});