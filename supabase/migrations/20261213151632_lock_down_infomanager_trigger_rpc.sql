-- Prevent direct RPC invocation of the trigger-only InfoManager enqueue function.
begin;
revoke all on function public.enqueue_infomanager_teams() from public, anon, authenticated;
commit;
