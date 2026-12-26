-- The Edge Function validates the caller JWT and session ownership before
-- inserting assistant messages through the service_role client.
-- Grant only the INSERT privilege required by that server-side write path.
grant insert on table public.ai_learning_messages to service_role;
