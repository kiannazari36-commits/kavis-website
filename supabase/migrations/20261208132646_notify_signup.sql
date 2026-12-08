-- E-mail the app owner when a new account is created (Edge Function notify-signup, called with the job key).
-- net.http_post only queues the call, and any error is swallowed, so a sign-up can never fail because of this.
create or replace function private.notify_signup() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  begin
    perform private.call_job('notify-signup', jsonb_build_object('user_id', new.id));
  exception when others then
    null;
  end;
  return new;
end $$;
revoke execute on function private.notify_signup() from public, anon, authenticated;

create trigger profiles_notify_signup after insert on public.profiles
  for each row execute function private.notify_signup();
